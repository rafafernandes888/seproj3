"""
ECRÃ 2 · DASHBOARD DO RESPONSÁVEL
- contadores do dia, filtros e lista de todos os incidentes (UC02)
- Atribuir / Reatribuir (UC03)
- Agendar recolha ou entrega (UC05) — e reagendar se a recolha não foi realizada
- Ver → Ecrã 3 (só leitura)
"""
from datetime import date, datetime, time

import streamlit as st

import logica as L
from ecras import detalhe
from ecras.estilo import avisar, badge, cabecalho_tabela, contador, html, ir, mostrar_aviso, titulo_seccao


def mostrar(utilizador):
    if st.session_state.pagina == "detalhe":
        detalhe.mostrar(utilizador, st.session_state.incidente, "Dashboard")
    else:
        dashboard(utilizador)


def dashboard(utilizador):
    hora = datetime.now().hour
    saudacao = "Bom dia" if hora < 13 else "Boa tarde" if hora < 20 else "Boa noite"
    st.markdown(f"## {saudacao}, {utilizador['nome'].split()[0]}")
    html(f"<p class='sub'>Resumo da equipa · {date.today().strftime('%d/%m/%Y')}</p>")
    mostrar_aviso()

    # ---------- Contadores ----------
    numeros = L.contadores()
    for coluna, (texto, numero) in zip(st.columns(4), numeros.items()):
        coluna.markdown(contador(numero, texto), unsafe_allow_html=True)
    st.write("")

    # ---------- Filtros ----------
    titulo, f_estado, f_tecnico = st.columns([2, 1.5, 1.5], vertical_alignment="bottom")
    titulo.markdown("<p class='titulo-seccao' style='font-size:1.3rem'>Incidentes</p>", unsafe_allow_html=True)
    estado = f_estado.selectbox("Estado", ["Todos"] + L.ESTADOS)
    tecnicos = L.utilizadores("Técnico")
    tecnico = f_tecnico.selectbox("Técnico", ["Todos", "Por atribuir"] + [t["nome"] for t in tecnicos])

    lista = L.incidentes()
    if estado != "Todos":
        lista = [i for i in lista if i["estado"] == estado]
    if tecnico == "Por atribuir":
        lista = [i for i in lista if not i["id_tecnico"]]
    elif tecnico != "Todos":
        lista = [i for i in lista if i["tecnico"] == tecnico]

    # ---------- Tabela ----------
    larguras = [1.05, 2.1, 1.05, 1.2, 1.15, 1.5, 1.3, 1.9, 0.7]
    cabecalho_tabela(["ID", "Título", "Categoria", "Prioridade", "Estado", "Técnico", "Ações", "", ""], larguras)
    if not lista:
        st.info("Não há incidentes com estes filtros.")
    for inc in lista:
        n = inc["id_incidente"]
        with st.container(key=f"linha_{n}"):
            c = st.columns(larguras, vertical_alignment="center")
            c[0].markdown(f"**{L.codigo(n)}**")
            c[1].write(inc["titulo"])
            c[2].write(inc["categoria"])
            c[3].markdown(badge(inc["prioridade"]), unsafe_allow_html=True)
            c[4].markdown(badge(inc["estado"]), unsafe_allow_html=True)
            c[5].markdown(inc["tecnico"] or "<span class='mini'>por atribuir</span>", unsafe_allow_html=True)

            if inc["estado"] != "Resolvido":
                rotulo = "Reatribuir" if inc["id_tecnico"] else "Atribuir"
                tipo = "secondary" if inc["id_tecnico"] else "primary"
                if c[6].button(rotulo, key=f"atr_{n}", type=tipo, width="stretch"):
                    ir("lista", incidente=n, acao="atribuir")
            if L.pode_agendar_recolha(inc):
                rotulo = "Reagendar recolha" if L.agendamentos(n) else "Agendar recolha"
                if c[7].button(rotulo, key=f"rec_{n}", width="stretch"):
                    ir("lista", incidente=n, acao="Recolha")
            elif L.pode_agendar_entrega(inc):
                if c[7].button("Agendar entrega", key=f"ent_{n}", width="stretch"):
                    ir("lista", incidente=n, acao="Entrega")
            if c[8].button("Ver", key=f"ver_{n}", width="stretch"):
                ir("detalhe", incidente=n)

    # ---------- Painel da ação escolhida ----------
    acao = st.session_state.get("acao")
    if acao:
        st.write("")
        inc = L.incidente(st.session_state.incidente)
        if acao == "atribuir":
            painel_atribuir(utilizador, inc, tecnicos)
        else:
            painel_agendar(utilizador, inc, acao)


def painel_atribuir(utilizador, inc, tecnicos):
    reatribuir = bool(inc["id_tecnico"])
    with st.container(key="cartao_atribuir"):
        titulo_seccao(f"{'Reatribuir' if reatribuir else 'Atribuir'} · {L.codigo(inc['id_incidente'])} · {inc['titulo']}")
        with st.form("form_atribuir", border=False):
            c1, c2 = st.columns(2)
            c1.text_input("Técnico atual", value=inc["tecnico"] or "por atribuir", disabled=True)
            outros = [t for t in tecnicos if t["id_utilizador"] != inc["id_tecnico"]]
            escolhido = c2.selectbox("Novo técnico *", [t["nome"] for t in outros])
            if reatribuir:
                html(f"<div class='aviso'>As intervenções que {inc['tecnico'].split()[0]} já registou ficam no histórico.</div>")
                st.write("")
            b1, b2, _ = st.columns([1, 1, 5])
            confirmar = b1.form_submit_button("Confirmar", type="primary", width="stretch")
            cancelar = b2.form_submit_button("Cancelar", width="stretch")
        if cancelar:
            ir("lista")
        if confirmar:
            try:
                id_tecnico = next(t["id_utilizador"] for t in outros if t["nome"] == escolhido)
                L.atribuir(inc["id_incidente"], id_tecnico, utilizador["id_utilizador"])
                avisar(f"{L.codigo(inc['id_incidente'])} atribuído a {escolhido}.")
                ir("lista")
            except L.ErroRegra as erro:
                st.error(str(erro))


def painel_agendar(utilizador, inc, tipo):
    with st.container(key="cartao_agendar"):
        titulo_seccao(f"Agendar {tipo.lower()} · {L.codigo(inc['id_incidente'])} · {inc['titulo']}")
        with st.form("form_agendar", border=False):
            c1, c2, c3 = st.columns(3)
            c1.text_input("Tipo", value=tipo, disabled=True)
            dia = c2.date_input("Data *", value=date.today(), format="DD/MM/YYYY")
            hora = c3.time_input("Hora *", value=time(10, 0), step=900)
            b1, b2, _ = st.columns([1, 1, 5])
            confirmar = b1.form_submit_button("Agendar", type="primary", width="stretch")
            cancelar = b2.form_submit_button("Cancelar", width="stretch")
        if cancelar:
            ir("lista")
        if confirmar:
            try:
                data_hora = datetime.combine(dia, hora).strftime("%Y-%m-%d %H:%M")
                L.agendar(inc["id_incidente"], utilizador["id_utilizador"], tipo, data_hora)
                avisar(f"{tipo} de {L.codigo(inc['id_incidente'])} agendada para {L.data_curta(data_hora)}.")
                ir("lista")
            except L.ErroRegra as erro:
                st.error(str(erro))
