# HelpDesk · Grupo 3 — regras de negócio. Só este ficheiro grava na base de dados;
# se uma regra falha, lança ErroRegra e nada é gravado.
from datetime import datetime

from werkzeug.security import check_password_hash, generate_password_hash

from bd.db import ligar

# Listas fixas e utilidades
CATEGORIAS = ["Hardware", "Software", "Rede", "Acessos", "Outro"]
DEPARTAMENTOS = ["Financeiro", "Recursos Humanos", "Comercial", "Operações", "TI"]
PRIORIDADES = ["Baixa", "Média", "Alta"]
ESTADOS = ["Aberto", "Em curso", "Resolvido"]
PERFIS = ["Colaborador", "Técnico", "Responsável", "Administrador"]
PERFIS_PLURAL = {"Colaborador": "Colaboradores", "Técnico": "Técnicos",
                 "Responsável": "Responsáveis", "Administrador": "Administradores"}


class ErroRegra(Exception):
    pass


def agora():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def codigo(id_incidente):
    return f"INC-{id_incidente:04d}"


def username(id_utilizador):
    return f"U{id_utilizador:03d}"


def data_curta(texto):
    return datetime.strptime(texto, "%Y-%m-%d %H:%M").strftime("%d/%m %H:%M") if texto else ""


def data_longa(texto):
    return datetime.strptime(texto, "%Y-%m-%d %H:%M").strftime("%d/%m/%Y %H:%M") if texto else ""


def _executar(sql, parametros=()):
    with ligar() as con:
        return [dict(linha) for linha in con.execute(sql, parametros).fetchall()]


def _historico(con, id_incidente, id_utilizador, texto, estado_novo=None):
    con.execute(
        "INSERT INTO intervencao (id_incidente, id_utilizador, data_hora, descricao, estado_novo) VALUES (%s, %s, %s, %s, %s)",
        (id_incidente, id_utilizador, agora(), texto, estado_novo),
    )


# Consultas
def utilizadores(perfil=None):
    if perfil:
        return _executar("SELECT * FROM utilizador WHERE perfil = %s AND ativo = 1 ORDER BY nome", (perfil,))
    return _executar("SELECT * FROM utilizador ORDER BY id_utilizador")


def utilizador(id_utilizador):
    linhas = _executar("SELECT * FROM utilizador WHERE id_utilizador = %s", (id_utilizador,))
    return linhas[0] if linhas else None


_SQL_INCIDENTES = """SELECT i.*, c.nome AS colaborador, t.nome AS tecnico
                     FROM incidente i
                     JOIN utilizador c ON c.id_utilizador = i.id_colaborador
                     LEFT JOIN utilizador t ON t.id_utilizador = i.id_tecnico"""


def incidentes(id_colaborador=None, id_tecnico=None):
    if id_colaborador:
        return _executar(_SQL_INCIDENTES + " WHERE i.id_colaborador = %s ORDER BY i.id_incidente DESC", (id_colaborador,))
    if id_tecnico:
        return _executar(_SQL_INCIDENTES + " WHERE i.id_tecnico = %s ORDER BY i.id_incidente DESC", (id_tecnico,))
    return _executar(_SQL_INCIDENTES + " ORDER BY i.id_incidente DESC")


def incidente(id_incidente):
    linhas = _executar(_SQL_INCIDENTES + " WHERE i.id_incidente = %s", (id_incidente,))
    if not linhas:
        raise ErroRegra("Incidente não encontrado.")
    return linhas[0]


def historico_colaborador(id_incidente):
    visivel = []
    for h in historico(id_incidente):
        tecnica = h["perfil"] == "Técnico" and not h["descricao"].startswith(("Recolha", "Entrega", "Indicou"))
        if not tecnica:
            visivel.append(h)
        elif h["estado_novo"]:
            h["descricao"] = "O técnico atualizou o pedido."
            visivel.append(h)
    return visivel


def historico(id_incidente):
    return _executar(
        """SELECT h.*, u.nome AS autor, u.perfil
           FROM intervencao h JOIN utilizador u ON u.id_utilizador = h.id_utilizador
           WHERE h.id_incidente = %s ORDER BY h.data_hora, h.id_intervencao""",
        (id_incidente,),
    )


def agendamentos(id_incidente):
    return _executar("SELECT * FROM agendamento WHERE id_incidente = %s ORDER BY id_agendamento", (id_incidente,))


def materiais(id_incidente):
    return _executar("SELECT * FROM material WHERE id_incidente = %s ORDER BY id_material", (id_incidente,))


def _ultimo(id_incidente, tipo):
    lista = [a for a in agendamentos(id_incidente) if a["tipo"] == tipo]
    return lista[-1] if lista else None


def agendamento_pendente(id_incidente):
    pendentes = [a for a in agendamentos(id_incidente) if a["estado"] == "Agendado"]
    return pendentes[-1] if pendentes else None


def aguarda_recolha(inc):
    recolha = _ultimo(inc["id_incidente"], "Recolha")
    return bool(inc["necessita_recolha"]) and (recolha is None or recolha["estado"] != "Realizado")


def data_minima(id_incidente, tipo):
    datas = []
    anterior = _ultimo(id_incidente, tipo)
    if anterior:
        datas.append(anterior["data_hora_prevista"])
    if tipo == "Entrega":
        recolha = _ultimo(id_incidente, "Recolha")
        if recolha:
            datas += [recolha["data_hora_prevista"], recolha["data_hora_realizacao"] or ""]
    return max(datas) if datas else None


def pode_agendar_recolha(inc):
    if not inc["necessita_recolha"] or inc["estado"] == "Resolvido":
        return False
    ultima = _ultimo(inc["id_incidente"], "Recolha")
    return ultima is None or ultima["estado"] == "Não realizado"


def pode_agendar_entrega(inc):
    if inc["estado"] != "Resolvido":
        return False
    recolha = _ultimo(inc["id_incidente"], "Recolha")
    if recolha is None or recolha["estado"] != "Realizado":
        return False
    entrega = _ultimo(inc["id_incidente"], "Entrega")
    return entrega is None or entrega["estado"] == "Não realizado"


# Para os ecrãs: barra de progresso, próximo passo e ordenação

def fase(inc):
    passos = ["Registado", "Atribuído", "Em curso", "Resolvido"]
    recolha = _ultimo(inc["id_incidente"], "Recolha")
    if recolha and recolha["estado"] == "Realizado":
        passos.append("Entregue")
    if inc["estado"] == "Resolvido":
        entrega = _ultimo(inc["id_incidente"], "Entrega")
        atual = 4 if entrega and entrega["estado"] == "Realizado" else 3
    elif inc["estado"] == "Em curso":
        atual = 2
    else:
        atual = 1 if inc["id_tecnico"] else 0
    return passos, atual


def proximo_passo(inc):
    pendente = agendamento_pendente(inc["id_incidente"])
    if pendente:
        return f"{pendente['tipo']} do equipamento marcada para {data_curta(pendente['data_hora_prevista'])}."
    if inc["estado"] == "Resolvido":
        if pode_agendar_entrega(inc):
            return "Resolvido. A equipa vai marcar a entrega do equipamento."
        return "Resolvido."
    if not inc["id_tecnico"]:
        return "À espera de ser atribuído a um técnico."
    if aguarda_recolha(inc):
        return "O técnico pediu a recolha do equipamento. A data vai ser marcada."
    if inc["estado"] == "Aberto":
        return f"Atribuído a {inc['tecnico']}. A análise vai começar."
    return f"Em tratamento por {inc['tecnico']}."


def o_que_fazer(inc):
    pendente = agendamento_pendente(inc["id_incidente"])
    if pendente:
        return f"Registar o resultado da {pendente['tipo'].lower()} ({data_curta(pendente['data_hora_prevista'])})"
    if inc["estado"] == "Resolvido":
        return "Nada a fazer"
    if aguarda_recolha(inc):
        return "À espera que a recolha seja marcada"
    if inc["estado"] == "Aberto":
        return "Começar a análise"
    return "Continuar o tratamento"


ORDEM_PRIORIDADE = {"Alta": 0, "Média": 1, "Baixa": 2}


def por_prioridade(lista):
    # primeiro os por resolver, depois a prioridade (Alta primeiro), depois os mais antigos
    def ordem(i):
        return (i["estado"] == "Resolvido", ORDEM_PRIORIDADE[i["prioridade"]], i["data_hora_registo"])
    return sorted(lista, key=ordem)


def contar_estados(lista):
    resumo = {}
    for estado in ESTADOS:
        resumo[estado] = len([i for i in lista if i["estado"] == estado])
    return resumo


def contadores():
    todos = incidentes()
    hoje = datetime.now().strftime("%Y-%m-%d")
    agendados_hoje = _executar(
        "SELECT COUNT(*) AS n FROM agendamento WHERE estado = 'Agendado' AND data_hora_prevista LIKE %s", (hoje + "%",)
    )[0]["n"]
    por_reagendar = 0
    for inc in todos:
        if pode_agendar_recolha(inc) and _ultimo(inc["id_incidente"], "Recolha") is not None:
            por_reagendar += 1
        elif pode_agendar_entrega(inc) and _ultimo(inc["id_incidente"], "Entrega") is not None:
            por_reagendar += 1
    return {
        "Por atribuir": len([i for i in todos if not i["id_tecnico"] and i["estado"] != "Resolvido"]),
        "Em curso": len([i for i in todos if i["estado"] == "Em curso"]),
        "Recolhas/entregas hoje": agendados_hoje,
        "Por reagendar": por_reagendar,
    }


# Colaborador
def registar_incidente(id_colaborador, titulo, descricao, categoria, prioridade):
    if not titulo.strip() or not descricao.strip():
        raise ErroRegra("Preencha o título e a descrição do problema.")
    if categoria not in CATEGORIAS or prioridade not in PRIORIDADES:
        raise ErroRegra("Escolha a categoria e a prioridade.")
    departamento = utilizador(id_colaborador)["departamento"]
    if not departamento:
        raise ErroRegra("A sua conta não tem departamento. Fale com o administrador.")
    with ligar() as con:
        cursor = con.execute(
            """INSERT INTO incidente (id_colaborador, titulo, descricao, categoria, departamento, prioridade,
                                      estado, data_hora_registo, necessita_recolha)
               VALUES (%s, %s, %s, %s, %s, %s, 'Aberto', %s, 0)""",
            (id_colaborador, titulo.strip(), descricao.strip(), categoria, departamento, prioridade, agora()),
        )
        _historico(con, cursor.lastrowid, id_colaborador, "Incidente registado.", "Aberto")
        return cursor.lastrowid


# Responsável
def atribuir(id_incidente, id_tecnico, id_responsavel, prioridade=None):
    inc = incidente(id_incidente)
    if inc["estado"] == "Resolvido":
        raise ErroRegra("Um incidente resolvido já não pode ser atribuído.")
    tecnico = utilizador(id_tecnico)
    if not tecnico or tecnico["perfil"] != "Técnico" or not tecnico["ativo"]:
        raise ErroRegra("Escolha um técnico.")
    if inc["id_tecnico"] == id_tecnico:
        raise ErroRegra(f"O incidente já está atribuído a {tecnico['nome']}.")
    if prioridade and prioridade not in PRIORIDADES:
        raise ErroRegra("Prioridade inválida.")
    if inc["tecnico"]:
        texto = f"Reatribuído de {inc['tecnico']} para {tecnico['nome']}."
    else:
        texto = f"Atribuído a {tecnico['nome']}."
    with ligar() as con:
        con.execute("UPDATE incidente SET id_tecnico = %s WHERE id_incidente = %s", (id_tecnico, id_incidente))
        _historico(con, id_incidente, id_responsavel, texto)
        if prioridade and prioridade != inc["prioridade"]:
            con.execute("UPDATE incidente SET prioridade = %s WHERE id_incidente = %s", (prioridade, id_incidente))
            _historico(con, id_incidente, id_responsavel, f"Prioridade ajustada de {inc['prioridade']} para {prioridade}.")


def agendar(id_incidente, id_responsavel, tipo, data_hora):
    inc = incidente(id_incidente)
    if tipo == "Recolha" and not pode_agendar_recolha(inc):
        raise ErroRegra("Só é possível agendar a recolha se o técnico indicou que é necessária e não há outra pendente.")
    if tipo == "Entrega" and not pode_agendar_entrega(inc):
        raise ErroRegra("A entrega só se agenda depois de o incidente estar resolvido e o equipamento recolhido.")
    if not data_hora:
        raise ErroRegra("Indique a data e a hora.")
    try:
        quando = datetime.strptime(data_hora, "%Y-%m-%d %H:%M")
    except ValueError:
        raise ErroRegra("A data e a hora não são válidas.")
    if quando < datetime.now():
        raise ErroRegra("Não é possível agendar para uma data e hora que já passaram.")
    minima = data_minima(id_incidente, tipo)
    if minima and data_hora <= minima:
        raise ErroRegra(f"A {tipo.lower()} tem de ser depois de {data_curta(minima)} "
                        "(a tentativa anterior ou a recolha do equipamento).")
    with ligar() as con:
        con.execute(
            """INSERT INTO agendamento (id_incidente, id_responsavel, tipo, data_hora_prevista, estado)
               VALUES (%s, %s, %s, %s, 'Agendado')""",
            (id_incidente, id_responsavel, tipo, data_hora),
        )
        _historico(con, id_incidente, id_responsavel, f"{tipo} agendada para {data_curta(data_hora)}.")


# Técnico
def registar_intervencao(id_incidente, id_tecnico, descricao, estado_novo=None, solucao="",
                         material_nome="", material_quantidade=1, necessita_recolha=False):
    inc = incidente(id_incidente)
    if inc["id_tecnico"] != id_tecnico:
        raise ErroRegra("Só o técnico atribuído pode registar intervenções neste incidente.")
    if inc["estado"] == "Resolvido":
        raise ErroRegra("Este incidente já está resolvido.")
    if aguarda_recolha(inc):
        raise ErroRegra("O equipamento ainda não foi recolhido. Só pode registar intervenções depois da recolha realizada.")
    if not descricao.strip():
        raise ErroRegra("Descreva o que foi feito.")
    if estado_novo not in (None, "Em curso", "Resolvido"):
        raise ErroRegra("Estado inválido.")
    try:
        material_quantidade = int(material_quantidade)
    except (TypeError, ValueError):
        raise ErroRegra("A quantidade do material tem de ser um número.")

    if estado_novo == inc["estado"]:
        estado_novo = None
    if inc["estado"] == "Aberto" and estado_novo is None:
        estado_novo = "Em curso"
    if estado_novo == "Resolvido":
        if inc["estado"] != "Em curso":
            raise ErroRegra("O incidente tem de estar «Em curso» antes de ser resolvido.")
        if not solucao.strip():
            raise ErroRegra("Para resolver o incidente tem de escrever a solução.")
        # só resolve depois de o equipamento ser recolhido
        recolha = _ultimo(id_incidente, "Recolha")
        if (inc["necessita_recolha"] or necessita_recolha) and (recolha is None or recolha["estado"] != "Realizado"):
            raise ErroRegra("Ainda não pode resolver: o equipamento precisa de recolha e a recolha ainda não foi realizada.")
    if material_nome.strip() and material_quantidade < 1:
        raise ErroRegra("A quantidade do material tem de ser pelo menos 1.")

    with ligar() as con:
        if estado_novo:
            con.execute("UPDATE incidente SET estado = %s WHERE id_incidente = %s", (estado_novo, id_incidente))
        if estado_novo == "Resolvido":
            con.execute("UPDATE incidente SET solucao = %s WHERE id_incidente = %s", (solucao.strip(), id_incidente))
        if necessita_recolha and not inc["necessita_recolha"]:
            con.execute("UPDATE incidente SET necessita_recolha = 1 WHERE id_incidente = %s", (id_incidente,))
        if material_nome.strip():
            con.execute(
                "INSERT INTO material (id_incidente, nome, quantidade) VALUES (%s, %s, %s)",
                (id_incidente, material_nome.strip(), material_quantidade),
            )
        _historico(con, id_incidente, id_tecnico, descricao.strip(), estado_novo)
        if necessita_recolha and not inc["necessita_recolha"]:
            _historico(con, id_incidente, id_tecnico, "Indicou que é necessária a recolha do equipamento.")


def registar_resultado(id_agendamento, id_tecnico, realizado):
    linhas = _executar("SELECT * FROM agendamento WHERE id_agendamento = %s", (id_agendamento,))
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
            "UPDATE agendamento SET estado = %s, data_hora_realizacao = %s WHERE id_agendamento = %s",
            (estado, agora() if realizado else None, id_agendamento),
        )
        texto = f"{ag['tipo']} realizada." if realizado else f"{ag['tipo']} não realizada — é preciso reagendar."
        _historico(con, ag["id_incidente"], id_tecnico, texto)


# Administrador
def _validar_conta(nome, email, perfil, id_utilizador=None):
    if not nome.strip() or not email.strip():
        raise ErroRegra("Preencha o nome e o email.")
    if "@" not in email:
        raise ErroRegra("O email não é válido.")
    if perfil not in PERFIS:
        raise ErroRegra("Escolha um perfil.")
    repetido = _executar(
        "SELECT 1 FROM utilizador WHERE lower(email) = lower(%s) AND id_utilizador != %s",
        (email.strip(), id_utilizador or 0),
    )
    if repetido:
        raise ErroRegra("Já existe uma conta com esse email.")


def _validar_palavra_passe(palavra_passe, confirmacao):
    if len(palavra_passe) < 4:
        raise ErroRegra("A palavra-passe tem de ter pelo menos 4 caracteres.")
    if palavra_passe != confirmacao:
        raise ErroRegra("As palavras-passe não coincidem.")


def criar_conta(nome, email, perfil, departamento, palavra_passe, confirmacao):
    _validar_conta(nome, email, perfil)
    _validar_palavra_passe(palavra_passe, confirmacao)
    with ligar() as con:
        cursor = con.execute(
            "INSERT INTO utilizador (nome, email, perfil, departamento, palavra_passe) VALUES (%s, %s, %s, %s, %s)",
            (nome.strip(), email.strip(), perfil, departamento, generate_password_hash(palavra_passe)),
        )
        return username(cursor.lastrowid)


def editar_conta(id_utilizador, nome, email, perfil, departamento, ativo, palavra_passe="", confirmacao=""):
    _validar_conta(nome, email, perfil, id_utilizador)
    if palavra_passe or confirmacao:
        _validar_palavra_passe(palavra_passe, confirmacao)
    with ligar() as con:
        con.execute(
            "UPDATE utilizador SET nome = %s, email = %s, perfil = %s, departamento = %s, ativo = %s WHERE id_utilizador = %s",
            (nome.strip(), email.strip(), perfil, departamento, 1 if ativo else 0, id_utilizador),
        )
        if palavra_passe:
            con.execute(
                "UPDATE utilizador SET palavra_passe = %s WHERE id_utilizador = %s",
                (generate_password_hash(palavra_passe), id_utilizador),
            )


# Entrar
def autenticar(texto_username, palavra_passe):
    numero = texto_username.strip().upper().lstrip("U")
    conta = utilizador(int(numero)) if numero.isdigit() else None
    if not conta or not check_password_hash(conta["palavra_passe"], palavra_passe):
        raise ErroRegra("Utilizador ou palavra-passe errados.")
    if not conta["ativo"]:
        raise ErroRegra("Esta conta está desativada. Fale com o administrador.")
    return conta
