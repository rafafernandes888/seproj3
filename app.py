"""
HELPDESK — Grupo 3 · Servidor web (Flask)
Para abrir: correr este ficheiro (botão ▶ no VS Code) ou duplo clique em iniciar.bat.
O browser abre sozinho em http://localhost:5000

Cada função abaixo é uma ROTA: um endereço do site.
  - GET  = mostrar uma página
  - POST = receber um formulário, chamar a lógica e voltar a mostrar a página
As regras estão todas em logica.py; aqui só se liga o site à lógica.
"""
import os
import threading
import webbrowser
from datetime import date, datetime
from functools import wraps

from flask import Flask, flash, redirect, render_template, request, session, url_for

import logica as L
from bd.db import preparar_bd, repor

app = Flask(__name__)
app.secret_key = "helpdesk-grupo3"   # assina o cookie da sessão (num sistema real viria de uma variável de ambiente)
preparar_bd()

# Disponível em todos os templates: L.codigo, L.data_curta, etc.
app.jinja_env.globals["L"] = L


# ---------------------------------------------------------------------
# Sessão e permissões (RNF01: cada perfil só acede ao que pode)
# ---------------------------------------------------------------------
# Cada separador do browser tem a sua sessão (ver o script no topo de templates/base.html).
# O browser envia o cookie "separador" com o id do separador; a sessão guarda quem entrou em cada um:
#   session["contas"] = {"id-do-separador": id_utilizador, ...}
# Assim dá para ter, por exemplo, o Rui e a Marta abertos ao mesmo tempo em separadores diferentes.
def separador():
    return request.cookies.get("separador", "")


def utilizador_atual():
    id_utilizador = session.get("contas", {}).get(separador())
    return L.utilizador(id_utilizador) if id_utilizador else None


def requer(*perfis):
    """Decorador: só deixa entrar quem tem sessão iniciada e um dos perfis indicados."""
    def decorador(funcao):
        @wraps(funcao)
        def verificar(*args, **kwargs):
            eu = utilizador_atual()
            if not eu or not eu["ativo"]:
                return redirect(url_for("entrar"))
            if perfis and eu["perfil"] not in perfis:
                flash(f"Está ligado como {eu['nome']} ({eu['perfil']}), que não tem acesso a essa página.", "erro")
                return redirect(url_for("inicio"))
            return funcao(eu, *args, **kwargs)
        return verificar
    return decorador


# ---------------------------------------------------------------------
# Entrar e sair (UC08)
# ---------------------------------------------------------------------
@app.route("/entrar", methods=["GET", "POST"])
def entrar():
    if request.method == "GET" and utilizador_atual():   # este separador já tem sessão
        return redirect(url_for("inicio"))
    if request.method == "POST":
        try:
            conta = L.autenticar(request.form["username"], request.form["palavra_passe"])
            contas = session.get("contas", {})
            contas[separador()] = conta["id_utilizador"]
            session["contas"] = contas
            return redirect(url_for("inicio"))
        except L.ErroRegra as erro:
            flash(str(erro), "erro")
    return render_template("entrar.html")


@app.route("/sair")
def sair():
    """Sai só neste separador; os outros continuam com a sua sessão."""
    contas = session.get("contas", {})
    contas.pop(separador(), None)
    session["contas"] = contas
    return redirect(url_for("entrar"))


@app.route("/")
@requer()
def inicio(eu):
    """Cada perfil tem a sua página inicial."""
    if eu["perfil"] == "Administrador":
        return redirect(url_for("contas"))
    return redirect(url_for("lista_incidentes"))


# ---------------------------------------------------------------------
# Incidentes
# ---------------------------------------------------------------------
@app.route("/incidentes")
@requer("Colaborador", "Técnico", "Responsável")
def lista_incidentes(eu):
    if eu["perfil"] == "Colaborador":
        return render_template("colaborador_lista.html", eu=eu,
                               incidentes=L.incidentes(id_colaborador=eu["id_utilizador"]))

    if eu["perfil"] == "Técnico":
        todos = request.args.get("todos") == "1"
        lista = L.incidentes(id_tecnico=eu["id_utilizador"])
        if not todos:   # esconde os resolvidos, exceto se ainda houver recolha/entrega por realizar
            lista = [i for i in lista
                     if i["estado"] != "Resolvido" or L.agendamento_pendente(i["id_incidente"])]
        return render_template("tecnico_lista.html", eu=eu, incidentes=lista, todos=todos)

    # Responsável: Ecrã 2 · Dashboard (UC02), com filtros por estado e técnico
    filtro_estado = request.args.get("estado", "")
    filtro_tecnico = request.args.get("tecnico", "")
    filtro_departamento = request.args.get("departamento", "")
    lista = L.incidentes()
    if filtro_departamento:
        lista = [i for i in lista if i["departamento"] == filtro_departamento]
    if filtro_estado:
        lista = [i for i in lista if i["estado"] == filtro_estado]
    if filtro_tecnico == "0":
        lista = [i for i in lista if not i["id_tecnico"]]
    elif filtro_tecnico:
        lista = [i for i in lista if str(i["id_tecnico"]) == filtro_tecnico]
    hora = datetime.now().hour
    return render_template(
        "dashboard.html", eu=eu, incidentes=lista, contadores=L.contadores(), tecnicos=L.utilizadores("Técnico"),
        filtro_estado=filtro_estado, filtro_tecnico=filtro_tecnico, filtro_departamento=filtro_departamento, hoje=date.today().strftime("%d/%m/%Y"),
        saudacao="Bom dia" if hora < 13 else "Boa tarde" if hora < 20 else "Boa noite",
    )


@app.route("/incidentes/novo", methods=["GET", "POST"])
@requer("Colaborador")
def novo_incidente(eu):
    """Ecrã 1 · Registar incidente (UC01)."""
    if request.method == "POST":
        f = request.form
        try:
            novo = L.registar_incidente(eu["id_utilizador"], f["titulo"], f["descricao"],
                                        f.get("categoria", ""), f.get("departamento", ""), f.get("prioridade", ""))
            flash(f"Incidente {L.codigo(novo)} registado com sucesso.", "sucesso")
            return redirect(url_for("lista_incidentes"))
        except L.ErroRegra as erro:
            flash(str(erro), "erro")
    return render_template("novo_incidente.html", eu=eu, agora=L.data_longa(L.agora()), form=request.form)


@app.route("/incidentes/<int:id_incidente>")
@requer("Colaborador", "Técnico", "Responsável")
def detalhe(eu, id_incidente):
    """Ecrã 3 · Detalhe do incidente. Cada perfil só vê os incidentes a que tem acesso (RNF01)."""
    inc = L.incidente(id_incidente)
    if eu["perfil"] == "Colaborador" and inc["id_colaborador"] != eu["id_utilizador"]:
        return redirect(url_for("lista_incidentes"))
    if eu["perfil"] == "Técnico" and inc["id_tecnico"] != eu["id_utilizador"]:
        return redirect(url_for("lista_incidentes"))
    return render_template(
        "detalhe.html", eu=eu, inc=inc,
        historico=L.historico(id_incidente),
        agendamentos=L.agendamentos(id_incidente),
        materiais=L.materiais(id_incidente),
        tecnicos=L.utilizadores("Técnico"),
    )


def voltar():
    """Depois de uma ação, volta à página de onde veio (dashboard ou detalhe)."""
    return redirect(request.referrer or url_for("lista_incidentes"))


@app.route("/incidentes/<int:id_incidente>/atribuir", methods=["POST"])
@requer("Responsável")
def atribuir(eu, id_incidente):
    """UC03 · Atribuir ou reatribuir (e ajustar a prioridade)."""
    try:
        L.atribuir(id_incidente, int(request.form["id_tecnico"]), eu["id_utilizador"], request.form.get("prioridade"))
        inc = L.incidente(id_incidente)
        flash(f"{L.codigo(id_incidente)} atribuído a {inc['tecnico']}.", "sucesso")
    except L.ErroRegra as erro:
        flash(str(erro), "erro")
    return voltar()


@app.route("/incidentes/<int:id_incidente>/agendar", methods=["POST"])
@requer("Responsável")
def agendar(eu, id_incidente):
    """UC05 · Agendar recolha ou entrega. O browser envia '2026-12-01T10:00'."""
    try:
        data_hora = request.form.get("data_hora", "").replace("T", " ")
        L.agendar(id_incidente, eu["id_utilizador"], request.form["tipo"], data_hora)
        flash(f"{request.form['tipo']} de {L.codigo(id_incidente)} agendada para {L.data_curta(data_hora)}.", "sucesso")
    except L.ErroRegra as erro:
        flash(str(erro), "erro")
    return voltar()


@app.route("/incidentes/<int:id_incidente>/intervencao", methods=["POST"])
@requer("Técnico")
def intervencao(eu, id_incidente):
    """UC04 · UC09 · UC10 · Registar intervenção, mudar estado, material, necessidade de recolha."""
    f = request.form
    try:
        L.registar_intervencao(
            id_incidente, eu["id_utilizador"], f.get("descricao", ""),
            f.get("estado_novo") or None, f.get("solucao", ""),
            f.get("material", ""), int(f.get("quantidade") or 1), "necessita_recolha" in f,
        )
        flash("Intervenção registada.", "sucesso")
    except L.ErroRegra as erro:
        flash(str(erro), "erro")
    return voltar()


@app.route("/agendamentos/<int:id_agendamento>/resultado", methods=["POST"])
@requer("Técnico")
def resultado(eu, id_agendamento):
    """UC06 · Registar se a recolha/entrega foi realizada."""
    try:
        L.registar_resultado(id_agendamento, eu["id_utilizador"], request.form["realizado"] == "1")
        flash("Resultado registado.", "sucesso")
    except L.ErroRegra as erro:
        flash(str(erro), "erro")
    return voltar()


# ---------------------------------------------------------------------
# Administrador: contas e dados (UC07)
# ---------------------------------------------------------------------
@app.route("/contas", methods=["GET", "POST"])
@requer("Administrador")
def contas(eu):
    if request.method == "POST":
        f = request.form
        try:
            novo = L.criar_conta(f["nome"], f["email"], f["perfil"], f["departamento"], f["palavra_passe"],
                                f.get("confirmacao", ""))
            flash(f"Conta criada. Username: {novo} · palavra-passe: a que definiu.", "sucesso")
            return redirect(url_for("contas"))
        except L.ErroRegra as erro:
            flash(str(erro), "erro")
    return render_template("contas.html", eu=eu, contas=L.utilizadores(), form=request.form)


@app.route("/contas/<int:id_utilizador>", methods=["GET", "POST"])
@requer("Administrador")
def editar_conta(eu, id_utilizador):
    conta = L.utilizador(id_utilizador)
    if request.method == "POST":
        f = request.form
        ativo = "ativo" in f or id_utilizador == eu["id_utilizador"]   # não se pode desativar a si próprio
        try:
            L.editar_conta(id_utilizador, f["nome"], f["email"], f["perfil"], f["departamento"], ativo,
                           f.get("palavra_passe", ""), f.get("confirmacao", ""))
            flash(f"Conta {L.username(id_utilizador)} atualizada.", "sucesso")
            return redirect(url_for("contas"))
        except L.ErroRegra as erro:
            flash(str(erro), "erro")
    return render_template("conta_editar.html", eu=eu, conta=conta)


@app.route("/dados/<modo>", methods=["POST"])
@requer("Administrador")
def dados(eu, modo):
    """Apagar tudo (começar do zero) ou carregar os dados de demonstração."""
    repor(demo=(modo == "demo"))
    session.clear()
    flash("Dados de demonstração carregados. Entre com U001 / 1234." if modo == "demo"
          else "Base de dados limpa. Entre com U001 / admin.", "sucesso")
    return redirect(url_for("entrar"))


@app.errorhandler(L.ErroRegra)
def erro_regra(erro):
    """Qualquer regra falhada que não foi tratada na rota: mostra a mensagem e volta ao início."""
    flash(str(erro), "erro")
    return redirect(url_for("inicio"))


if __name__ == "__main__":
    # Abre o browser uma só vez (o modo debug arranca o servidor duas vezes para poder recarregar o código)
    if not os.environ.get("WERKZEUG_RUN_MAIN") and os.environ.get("ABRIR_BROWSER", "1") == "1":
        threading.Timer(1.5, lambda: webbrowser.open("http://localhost:5000")).start()
        print("\n  HelpDesk a correr em http://localhost:5000  ·  para parar: Ctrl+C ou fechar esta janela\n")
    # debug=True: ao gravar um .py ou .html o servidor recarrega sozinho (basta F5 no browser)
    # HOST=0.0.0.0 no Docker, para o site ser visível fora do contentor
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=5000, debug=True)
