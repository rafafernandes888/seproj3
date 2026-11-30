"""
ECRÃS DO TÉCNICO
- lista:   os incidentes atribuídos a si (RNF01)
- detalhe: Ecrã 3 · registar intervenções, resolver, material, recolha (ver ecras/detalhe.py)
"""
import streamlit as st

import logica as L
from ecras import detalhe
from ecras.estilo import badge, cabecalho_tabela, html, ir


def mostrar(utilizador):
    if st.session_state.pagina == "detalhe":
        detalhe.mostrar(utilizador, st.session_state.incidente, "Os meus incidentes")
    else:
        lista(utilizador)


def lista(utilizador):
    st.markdown("## Os meus incidentes")
    html("<p class='sub'>Incidentes atribuídos a si pelo responsável da equipa.</p>")
    ver_resolvidos = st.toggle("Mostrar também os resolvidos")

    meus = L.incidentes(id_tecnico=utilizador["id_utilizador"])
    if not ver_resolvidos:
        meus = [i for i in meus if i["estado"] != "Resolvido"]
    if not meus:
        st.info("Não tem incidentes por tratar.")
        return

    larguras = [1.1, 3, 1.2, 1.1, 1.2, 1.6, 0.9]
    cabecalho_tabela(["ID", "Título", "Categoria", "Prioridade", "Estado", "Colaborador", ""], larguras)
    for inc in meus:
        with st.container(key=f"linha_{inc['id_incidente']}"):
            c = st.columns(larguras, vertical_alignment="center")
            c[0].markdown(f"**{L.codigo(inc['id_incidente'])}**")
            c[1].write(inc["titulo"])
            c[2].write(inc["categoria"])
            c[3].markdown(badge(inc["prioridade"]), unsafe_allow_html=True)
            c[4].markdown(badge(inc["estado"]), unsafe_allow_html=True)
            c[5].write(inc["colaborador"])
            if c[6].button("Abrir", key=f"abrir_{inc['id_incidente']}", width="stretch"):
                ir("detalhe", incidente=inc["id_incidente"])
