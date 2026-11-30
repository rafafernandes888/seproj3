"""
LÓGICA DO HELPDESK (camada do meio da arquitetura da PL05)

Os ecrãs nunca escrevem na base de dados: chamam as funções deste ficheiro.
Cada função confirma as regras de negócio. Se uma regra falhar, lança ErroRegra
com uma mensagem clara (RNF02) e NADA é gravado.

Índice
  1. Listas fixas e utilidades
  2. Consultas (ler dados)
  3. Ações do Colaborador   — registar incidente
  4. Ações do Responsável   — atribuir/reatribuir, agendar recolha/entrega
  5. Ações do Técnico       — registar intervenção, registar resultado da recolha/entrega
  6. Ações do Administrador — criar conta
"""
from datetime import datetime

from bd.db import ligar

# ---------------------------------------------------------------------
# 1. Listas fixas e utilidades
# ---------------------------------------------------------------------
CATEGORIAS = ["Hardware", "Software", "Rede", "Acessos", "Outro"]
DEPARTAMENTOS = ["Financeiro", "Recursos Humanos", "Comercial", "Operações", "TI"]
PRIORIDADES = ["Baixa", "Média", "Alta"]
ESTADOS = ["Aberto", "Em curso", "Resolvido"]
PERFIS = ["Colaborador", "Técnico", "Responsável", "Administrador"]


class ErroRegra(Exception):
    """Uma regra não foi cumprida. O ecrã mostra a mensagem ao utilizador."""


def agora():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def codigo(id_incidente):
    """1 -> 'INC-0001'"""
    return f"INC-{id_incidente:04d}"


def data_curta(texto):
    """'2026-11-19 09:40' -> '19/11 09:40'"""
    return datetime.strptime(texto, "%Y-%m-%d %H:%M").strftime("%d/%m %H:%M") if texto else ""


def data_longa(texto):
    """'2026-11-19 09:40' -> '19/11/2026 09:40'"""
    return datetime.strptime(texto, "%Y-%m-%d %H:%M").strftime("%d/%m/%Y %H:%M") if texto else ""


def _executar(sql, parametros=()):
    with ligar() as con:
        return [dict(linha) for linha in con.execute(sql, parametros).fetchall()]


def _historico(con, id_incidente, id_utilizador, texto, estado_novo=None):
    """Acrescenta uma linha ao histórico do incidente (RNF03: data/hora e autor)."""
    con.execute(
        "INSERT INTO intervencao (id_incidente, id_utilizador, data_hora, descricao, estado_novo) VALUES (?, ?, ?, ?, ?)",
        (id_incidente, id_utilizador, agora(), texto, estado_novo),
    )


# ---------------------------------------------------------------------
# 2. Consultas
# ---------------------------------------------------------------------
def utilizadores(perfil=None):
    if perfil:
        return _executar("SELECT * FROM utilizador WHERE perfil = ? ORDER BY nome", (perfil,))
    return _executar("SELECT * FROM utilizador ORDER BY id_utilizador")


def utilizador(id_utilizador):
    linhas = _executar("SELECT * FROM utilizador WHERE id_utilizador = ?", (id_utilizador,))
    return linhas[0] if linhas else None


def incidentes(id_colaborador=None, id_tecnico=None):
    """Lista de incidentes com o nome do colaborador e do técnico. Filtra por colaborador ou técnico (RNF01)."""
    sql = """SELECT i.*, c.nome AS colaborador, t.nome AS tecnico
             FROM incidente i
             JOIN utilizador c ON c.id_utilizador = i.id_colaborador
             LEFT JOIN utilizador t ON t.id_utilizador = i.id_tecnico
             WHERE (? IS NULL OR i.id_colaborador = ?)
               AND (? IS NULL OR i.id_tecnico = ?)
             ORDER BY i.id_incidente DESC"""
    return _executar(sql, (id_colaborador, id_colaborador, id_tecnico, id_tecnico))


def incidente(id_incidente):
    for inc in incidentes():
        if inc["id_incidente"] == id_incidente:
            return inc
    raise ErroRegra("Incidente não encontrado.")


def historico(id_incidente):
    return _executar(
        """SELECT h.*, u.nome AS autor, u.perfil
           FROM intervencao h JOIN utilizador u ON u.id_utilizador = h.id_utilizador
           WHERE h.id_incidente = ? ORDER BY h.data_hora, h.id_intervencao""",
        (id_incidente,),
    )


def agendamentos(id_incidente):
    return _executar("SELECT * FROM agendamento WHERE id_incidente = ? ORDER BY id_agendamento", (id_incidente,))


def materiais(id_incidente):
    return _executar("SELECT * FROM material WHERE id_incidente = ? ORDER BY id_material", (id_incidente,))


def _ultimo(id_incidente, tipo):
    """O agendamento mais recente de um tipo ('Recolha' ou 'Entrega'), ou None."""
    lista = [a for a in agendamentos(id_incidente) if a["tipo"] == tipo]
    return lista[-1] if lista else None


def pode_agendar_recolha(inc):
    """RNG06: só se o técnico indicou a necessidade. Pode reagendar se a última recolha não foi realizada."""
    if not inc["necessita_recolha"] or inc["estado"] == "Resolvido":
        return False
    ultima = _ultimo(inc["id_incidente"], "Recolha")
    return ultima is None or ultima["estado"] == "Não realizado"


def pode_agendar_entrega(inc):
    """A entrega só faz sentido depois de resolvido e se o equipamento foi mesmo recolhido."""
    if inc["estado"] != "Resolvido":
        return False
    recolha = _ultimo(inc["id_incidente"], "Recolha")
    if recolha is None or recolha["estado"] != "Realizado":
        return False
    entrega = _ultimo(inc["id_incidente"], "Entrega")
    return entrega is None or entrega["estado"] == "Não realizado"


def contadores():
    """Números do dashboard do responsável."""
    todos = incidentes()
    hoje = datetime.now().strftime("%Y-%m-%d")
    agendados_hoje = _executar(
        "SELECT COUNT(*) AS n FROM agendamento WHERE estado = 'Agendado' AND data_hora_prevista LIKE ?", (hoje + "%",)
    )[0]["n"]
    por_reagendar = 0
    for inc in todos:
        if pode_agendar_recolha(inc) and _ultimo(inc["id_incidente"], "Recolha") is not None:
            por_reagendar += 1
    return {
        "Por atribuir": sum(1 for i in todos if not i["id_tecnico"] and i["estado"] != "Resolvido"),
        "Em curso": sum(1 for i in todos if i["estado"] == "Em curso"),
        "Recolhas/entregas hoje": agendados_hoje,
        "Recolhas por reagendar": por_reagendar,
    }


# ---------------------------------------------------------------------
# 3. Colaborador
# ---------------------------------------------------------------------
def registar_incidente(id_colaborador, titulo, descricao, categoria, departamento, prioridade):
    """UC01 · RNG01: fica ligado ao colaborador · RNG02: começa sempre em «Aberto»."""
    if not titulo.strip() or not descricao.strip():
        raise ErroRegra("Preencha o título e a descrição do problema.")
    if categoria not in CATEGORIAS or departamento not in DEPARTAMENTOS or prioridade not in PRIORIDADES:
        raise ErroRegra("Escolha a categoria, o departamento e a prioridade.")
    with ligar() as con:
        cursor = con.execute(
            """INSERT INTO incidente (id_colaborador, titulo, descricao, categoria, departamento, prioridade,
                                      estado, data_hora_registo, necessita_recolha)
               VALUES (?, ?, ?, ?, ?, ?, 'Aberto', ?, 0)""",
            (id_colaborador, titulo.strip(), descricao.strip(), categoria, departamento, prioridade, agora()),
        )
        _historico(con, cursor.lastrowid, id_colaborador, "Incidente registado.", "Aberto")
        return cursor.lastrowid


# ---------------------------------------------------------------------
# 4. Responsável
# ---------------------------------------------------------------------
def atribuir(id_incidente, id_tecnico, id_responsavel):
    """UC03 · RNG03: só o responsável atribui. Na reatribuição o histórico mantém-se."""
    inc = incidente(id_incidente)
    if inc["estado"] == "Resolvido":
        raise ErroRegra("Um incidente resolvido já não pode ser atribuído.")
    tecnico = utilizador(id_tecnico)
    if not tecnico or tecnico["perfil"] != "Técnico":
        raise ErroRegra("Escolha um técnico.")
    if inc["id_tecnico"] == id_tecnico:
        raise ErroRegra(f"O incidente já está atribuído a {tecnico['nome']}.")
    if inc["tecnico"]:
        texto = f"Reatribuído de {inc['tecnico']} para {tecnico['nome']}."
    else:
        texto = f"Atribuído a {tecnico['nome']}."
    with ligar() as con:
        con.execute("UPDATE incidente SET id_tecnico = ? WHERE id_incidente = ?", (id_tecnico, id_incidente))
        _historico(con, id_incidente, id_responsavel, texto)


def agendar(id_incidente, id_responsavel, tipo, data_hora):
    """UC05 · RNG05: sempre ligado a um incidente · RNG06: recolha só se o técnico indicou."""
    inc = incidente(id_incidente)
    if tipo == "Recolha" and not pode_agendar_recolha(inc):
        raise ErroRegra("Só é possível agendar a recolha se o técnico indicou que é necessária e não há outra pendente.")
    if tipo == "Entrega" and not pode_agendar_entrega(inc):
        raise ErroRegra("A entrega só se agenda depois de o incidente estar resolvido e o equipamento recolhido.")
    if not data_hora:
        raise ErroRegra("Indique a data e a hora.")
    with ligar() as con:
        con.execute(
            """INSERT INTO agendamento (id_incidente, id_responsavel, tipo, data_hora_prevista, estado)
               VALUES (?, ?, ?, ?, 'Agendado')""",
            (id_incidente, id_responsavel, tipo, data_hora),
        )
        _historico(con, id_incidente, id_responsavel, f"{tipo} agendada para {data_curta(data_hora)}.")


# ---------------------------------------------------------------------
# 5. Técnico
# ---------------------------------------------------------------------
def registar_intervencao(id_incidente, id_tecnico, descricao, estado_novo=None, solucao="",
                         material_nome="", material_quantidade=1, necessita_recolha=False):
    """
    UC04 + UC09 + UC10.
    - Só o técnico atribuído intervém (RNF01).
    - A primeira intervenção passa o incidente de «Aberto» a «Em curso» (RNG02).
    - Só passa a «Resolvido» vindo de «Em curso» e com a solução escrita (RNG02, RNG04).
    """
    inc = incidente(id_incidente)
    if inc["id_tecnico"] != id_tecnico:
        raise ErroRegra("Só o técnico atribuído pode registar intervenções neste incidente.")
    if inc["estado"] == "Resolvido":
        raise ErroRegra("Este incidente já está resolvido.")
    if not descricao.strip():
        raise ErroRegra("Descreva o que foi feito.")

    if estado_novo == inc["estado"]:
        estado_novo = None
    if inc["estado"] == "Aberto" and estado_novo is None:
        estado_novo = "Em curso"
    if estado_novo == "Resolvido":
        if inc["estado"] != "Em curso":
            raise ErroRegra("O incidente tem de estar «Em curso» antes de ser resolvido.")
        if not solucao.strip():
            raise ErroRegra("Para resolver o incidente tem de escrever a solução.")
    if material_nome.strip() and int(material_quantidade) < 1:
        raise ErroRegra("A quantidade do material tem de ser pelo menos 1.")

    with ligar() as con:
        if estado_novo:
            con.execute("UPDATE incidente SET estado = ? WHERE id_incidente = ?", (estado_novo, id_incidente))
        if estado_novo == "Resolvido":
            con.execute("UPDATE incidente SET solucao = ? WHERE id_incidente = ?", (solucao.strip(), id_incidente))
        if necessita_recolha and not inc["necessita_recolha"]:
            con.execute("UPDATE incidente SET necessita_recolha = 1 WHERE id_incidente = ?", (id_incidente,))
        if material_nome.strip():
            con.execute(
                "INSERT INTO material (id_incidente, nome, quantidade) VALUES (?, ?, ?)",
                (id_incidente, material_nome.strip(), int(material_quantidade)),
            )
        _historico(con, id_incidente, id_tecnico, descricao.strip(), estado_novo)
        if necessita_recolha and not inc["necessita_recolha"]:
            _historico(con, id_incidente, id_tecnico, "Indicou que é necessária a recolha do equipamento.")


def registar_resultado(id_agendamento, id_tecnico, realizado):
    """UC06: o técnico confirma se a recolha/entrega foi feita. Se não foi, o responsável reagenda."""
    linhas = _executar("SELECT * FROM agendamento WHERE id_agendamento = ?", (id_agendamento,))
    if not linhas:
        raise ErroRegra("Agendamento não encontrado.")
    ag = linhas[0]
    inc = incidente(ag["id_incidente"])
    if inc["id_tecnico"] != id_tecnico:
        raise ErroRegra("Só o técnico atribuído pode registar o resultado.")
    if ag["estado"] != "Agendado":
        raise ErroRegra("Este agendamento já tem resultado.")
    estado = "Realizado" if realizado else "Não realizado"
    with ligar() as con:
        con.execute(
            "UPDATE agendamento SET estado = ?, data_hora_realizacao = ? WHERE id_agendamento = ?",
            (estado, agora() if realizado else None, id_agendamento),
        )
        texto = f"{ag['tipo']} realizada." if realizado else f"{ag['tipo']} não realizada — é preciso reagendar."
        _historico(con, ag["id_incidente"], id_tecnico, texto)


# ---------------------------------------------------------------------
# 6. Administrador
# ---------------------------------------------------------------------
def criar_conta(nome, email, perfil, departamento):
    """UC07: o administrador cria contas e atribui perfis."""
    if not nome.strip() or not email.strip():
        raise ErroRegra("Preencha o nome e o email.")
    if "@" not in email:
        raise ErroRegra("O email não é válido.")
    if perfil not in PERFIS:
        raise ErroRegra("Escolha um perfil.")
    if _executar("SELECT 1 FROM utilizador WHERE lower(email) = lower(?)", (email.strip(),)):
        raise ErroRegra("Já existe uma conta com esse email.")
    with ligar() as con:
        con.execute(
            "INSERT INTO utilizador (nome, email, perfil, departamento) VALUES (?, ?, ?, ?)",
            (nome.strip(), email.strip(), perfil, departamento),
        )
