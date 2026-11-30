"""
ECRÃS DO COLABORADOR
- lista:   «Os meus incidentes» (UC02 — só vê os seus, RNF01)
- novo:    Ecrã 1 · Registar incidente (UC01)
- detalhe: acompanha o estado, o histórico, as recolhas/entregas e a solução
"""
import streamlit as st

import logica as L
from ecras import detalhe
from ecras.estilo import avisar, badge, cabecalho_tabela, html, ir, mostrar_aviso


def mostrar(utilizador):
    pagina = st.session_state.pagina
    if pagina == "novo":
        novo_incidente(utilizador)
    elif pagina == "detalhe":
        detalhe.mostrar(utilizador, st.session_state.incidente, "Os meus incidentes")
    else:
        lista(utilizador)


def lista(utilizador):
    titulo, botao = st.columns([4, 1], vertical_alignment="bottom")
    titulo.markdown("## Os meus incidentes")
    titulo.markdown("<p class='sub'>Acompanhe aqui o estado dos problemas que registou.</p>", unsafe_allow_html=True)
    if botao.button("+ Novo incidente", type="primary", width="stretch"):
        ir("novo")
    mostrar_aviso()

    meus = L.incidentes(id_colaborador=utilizador["id_utilizador"])
    if not meus:
        st.info("Ainda não registou nenhum incidente.")
        return

    larguras = [1.1, 3, 1.2, 1.1, 1.2, 1.6, 0.8]
    cabecalho_tabela(["ID", "Título", "Categoria", "Prioridade", "Estado", "Técnico", ""], larguras)
    for inc in meus:
        with st.container(key=f"linha_{inc['id_incidente']}"):
            c = st.columns(larguras, vertical_alignment="center")
            c[0].markdown(f"**{L.codigo(inc['id_incidente'])}**")
            c[1].write(inc["titulo"])
            c[2].write(inc["categoria"])
            c[3].markdown(badge(inc["prioridade"]), unsafe_allow_html=True)
            c[4].markdown(badge(inc["estado"]), unsafe_allow_html=True)
            c[5].write(inc["tecnico"] or "por atribuir")
            if c[6].button("Ver", key=f"ver_{inc['id_incidente']}", width="stretch"):
                ir("detalhe", incidente=inc["id_incidente"])


def novo_incidente(utilizador):
    """Ecrã 1 do wireframe."""
    st.markdown("## Novo incidente")
    html("<p class='sub'>Descreva o problema. A equipa de TI acompanha a partir daqui.</p>")

    with st.container(key="cartao_novo"):
        with st.form("form_novo", border=False):
            titulo = st.text_input("Título *", placeholder="Ex.: O portátil não liga")
            descricao = st.text_area("Descrição do problema *", placeholder="Ex.: Desde esta manhã que o portátil não liga.")
            c1, c2, c3 = st.columns(3)
            categoria = c1.selectbox("Categoria *", L.CATEGORIAS, index=None, placeholder="Escolha…")
            departamentos = L.DEPARTAMENTOS
            meu = departamentos.index(utilizador["departamento"]) if utilizador["departamento"] in departamentos else None
            departamento = c2.selectbox("Departamento *", departamentos, index=meu, placeholder="Escolha…")
            prioridade = c3.selectbox("Prioridade *", L.PRIORIDADES, index=None, placeholder="Escolha…")
            a1, a2 = st.columns(2)
            a1.text_input("Data e hora (automático)", value=L.data_longa(L.agora()), disabled=True)
            a2.text_input("Estado (automático)", value="Aberto", disabled=True)

            b1, b2, _ = st.columns([1, 1, 5])
            submeter = b1.form_submit_button("Submeter", type="primary", width="stretch")
            cancelar = b2.form_submit_button("Cancelar", width="stretch")

        if cancelar:
            ir("lista")
        if submeter:
            try:
                novo = L.registar_incidente(
                    utilizador["id_utilizador"], titulo, descricao, categoria, departamento, prioridade
                )
                avisar(f"Incidente {L.codigo(novo)} registado com sucesso.")
                ir("lista")
            except L.ErroRegra as erro:
                st.error(str(erro))
