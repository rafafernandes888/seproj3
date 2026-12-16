# HelpDesk · Grupo 3 — servidor Flask: as páginas (rotas) e quem pode abrir cada uma.
import os
from datetime import date, datetime
from functools import wraps

from flask import Flask, flash, redirect, render_template, request, session, url_for

import logica as L

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "helpdesk-grupo3")

# deixa os templates usar as funções de logica.py
app.jinja_env.globals["L"] = L


# Sessão e permissões. Cada separador do browser tem a sua sessão (ver base.html).
def separador():
    return request.cookies.get("separador", "")


def utilizador_atual():
    id_utilizador = session.get("contas", {}).get(separador())
    return L.utilizador(id_utilizador) if id_utilizador else None


def requer(*perfis):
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


# Entrar e sair
@app.route("/entrar", methods=["GET", "POST"])
def entrar():
    if request.method == "GET" and utilizador_atual():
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
    contas = session.get("contas", {})
    contas.pop(separador(), None)
    session["contas"] = contas
    return redirect(url_for("entrar"))


@app.route("/")
@requer()
def inicio(eu):
    if eu["perfil"] == "Administrador":
        return redirect(url_for("contas"))
    return redirect(url_for("lista_incidentes"))


# Incidentes
@app.route("/incidentes")
@requer("Colaborador", "Técnico", "Responsável")
def lista_incidentes(eu):
    hora = datetime.now().hour
    saudacao = "Bom dia" if hora < 13 else "Boa tarde" if hora < 20 else "Boa noite"

    if eu["perfil"] == "Colaborador":
        meus = L.incidentes(id_colaborador=eu["id_utilizador"])
        return render_template("colaborador_lista.html", eu=eu, saudacao=saudacao,
                               incidentes=meus, resumo=L.contar_estados(meus))

    if eu["perfil"] == "Técnico":
        todos = request.args.get("todos") == "1"
        meus = L.incidentes(id_tecnico=eu["id_utilizador"])
        lista = meus
        if not todos:
            lista = [i for i in meus
                     if i["estado"] != "Resolvido" or L.agendamento_pendente(i["id_incidente"])]
        resumo = {
            "Por começar": len([i for i in meus if i["estado"] == "Aberto"]),
            "Em curso": len([i for i in meus if i["estado"] == "Em curso"]),
            "À espera de recolha": len([i for i in meus if i["estado"] != "Resolvido" and L.aguarda_recolha(i)]),
            "Recolhas/entregas por registar": len([i for i in meus if L.agendamento_pendente(i["id_incidente"])]),
        }
        return render_template("tecnico_lista.html", eu=eu, saudacao=saudacao, todos=todos,
                               incidentes=L.por_prioridade(lista), resumo=resumo)

    # Responsável: dashboard com filtros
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
    return render_template(
        "dashboard.html", eu=eu, incidentes=L.por_prioridade(lista), contadores=L.contadores(), tecnicos=L.utilizadores("Técnico"),
        filtro_estado=filtro_estado, filtro_tecnico=filtro_tecnico, filtro_departamento=filtro_departamento, hoje=date.today().strftime("%d/%m/%Y"),
        saudacao=saudacao,
    )


@app.route("/incidentes/novo", methods=["GET", "POST"])
@requer("Colaborador")
def novo_incidente(eu):
    if request.method == "POST":
        f = request.form
        try:
            novo = L.registar_incidente(eu["id_utilizador"], f["titulo"], f["descricao"],
                                        f.get("categoria", ""), f.get("prioridade", ""))
            flash(f"Incidente {L.codigo(novo)} registado com sucesso.", "sucesso")
            return redirect(url_for("lista_incidentes"))
        except L.ErroRegra as erro:
            flash(str(erro), "erro")
    return render_template("novo_incidente.html", eu=eu, agora=L.data_longa(L.agora()), form=request.form)


@app.route("/incidentes/<int:id_incidente>")
@requer("Colaborador", "Técnico", "Responsável")
def detalhe(eu, id_incidente):
    inc = L.incidente(id_incidente)
    if eu["perfil"] == "Colaborador" and inc["id_colaborador"] != eu["id_utilizador"]:
        return redirect(url_for("lista_incidentes"))
    if eu["perfil"] == "Técnico" and inc["id_tecnico"] != eu["id_utilizador"]:
        return redirect(url_for("lista_incidentes"))
    return render_template(
        "detalhe.html", eu=eu, inc=inc,
        historico=L.historico_colaborador(id_incidente) if eu["perfil"] == "Colaborador" else L.historico(id_incidente),
        agendamentos=L.agendamentos(id_incidente),
        materiais=L.materiais(id_incidente),
        tecnicos=L.utilizadores("Técnico"),
    )


def voltar():
    return redirect(request.referrer or url_for("lista_incidentes"))


@app.route("/incidentes/<int:id_incidente>/atribuir", methods=["POST"])
@requer("Responsável")
def atribuir(eu, id_incidente):
    try:
        id_tecnico = int(request.form.get("id_tecnico") or 0)
        L.atribuir(id_incidente, id_tecnico, eu["id_utilizador"], request.form.get("prioridade"))
        inc = L.incidente(id_incidente)
        flash(f"{L.codigo(id_incidente)} atribuído a {inc['tecnico']}.", "sucesso")
    except L.ErroRegra as erro:
        flash(str(erro), "erro")
    return voltar()


@app.route("/incidentes/<int:id_incidente>/agendar", methods=["POST"])
@requer("Responsável")
def agendar(eu, id_incidente):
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
    f = request.form
    try:
        L.registar_intervencao(
            id_incidente, eu["id_utilizador"], f.get("descricao", ""),
            f.get("estado_novo") or None, f.get("solucao", ""),
            f.get("material", ""), f.get("quantidade") or 1, "necessita_recolha" in f,
        )
        flash("Intervenção registada.", "sucesso")
    except L.ErroRegra as erro:
        flash(str(erro), "erro")
    return voltar()


@app.route("/agendamentos/<int:id_agendamento>/resultado", methods=["POST"])
@requer("Técnico")
def resultado(eu, id_agendamento):
    try:
        L.registar_resultado(id_agendamento, eu["id_utilizador"], request.form["realizado"] == "1")
        flash("Resultado registado.", "sucesso")
    except L.ErroRegra as erro:
        flash(str(erro), "erro")
    return voltar()


# Administrador: contas
@app.route("/contas", methods=["GET", "POST"])
@requer("Administrador")
def contas(eu):
    erro = None
    if request.method == "POST":
        f = request.form
        try:
            novo = L.criar_conta(f["nome"], f["email"], f["perfil"], f["departamento"], f["palavra_passe"],
                                f.get("confirmacao", ""))
            flash(f"Conta de {f['nome']} criada. Username: {novo}", "sucesso")
            return redirect(url_for("contas"))
        except L.ErroRegra as e:
            erro = str(e)
    todas = L.utilizadores()
    filtro = request.args.get("perfil", "")
    por_perfil = {}
    for perfil in L.PERFIS:
        por_perfil[perfil] = len([c for c in todas if c["perfil"] == perfil])
    lista = [c for c in todas if c["perfil"] == filtro] if filtro else todas
    return render_template("contas.html", eu=eu, contas=lista, por_perfil=por_perfil, filtro=filtro,
                           total=len(todas), form=request.form, erro=erro)


@app.route("/contas/<int:id_utilizador>", methods=["GET", "POST"])
@requer("Administrador")
def editar_conta(eu, id_utilizador):
    conta = L.utilizador(id_utilizador)
    if not conta:
        flash("Conta não encontrada.", "erro")
        return redirect(url_for("contas"))
    if request.method == "POST":
        f = request.form
        proprio = id_utilizador == eu["id_utilizador"]  # o admin não se desativa a si próprio
        ativo = "ativo" in f or proprio
        perfil = "Administrador" if proprio else f.get("perfil", "")
        try:
            L.editar_conta(id_utilizador, f["nome"], f["email"], perfil, f["departamento"], ativo,
                           f.get("palavra_passe", ""), f.get("confirmacao", ""))
            flash(f"Conta {L.username(id_utilizador)} atualizada.", "sucesso")
            return redirect(url_for("contas"))
        except L.ErroRegra as erro:
            flash(str(erro), "erro")
    return render_template("conta_editar.html", eu=eu, conta=conta)


@app.errorhandler(L.ErroRegra)
def erro_regra(erro):
    flash(str(erro), "erro")
    return redirect(url_for("inicio"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
