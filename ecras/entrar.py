"""
ECRÃ DE ENTRADA (UC08, simplificado)
Escolhe-se o utilizador numa lista. Não há palavra-passe: a autenticação ficou fora do âmbito (ver docs/decisoes.md).
"""
import streamlit as st

import logica as L
from bd.db import preparar_bd
from ecras.estilo import html


def mostrar():
    _, meio, _ = st.columns([1, 1.4, 1])
    with meio:
        st.write("")
        html("<div style='text-align:center;margin:30px 0 10px'><span class='logo' "
             "style='background:#5B2A86;font-size:1.4rem'>HelpDesk</span></div>")
        html("<p style='text-align:center' class='sub'>Registo e acompanhamento de incidentes de TI</p>")
        with st.container(key="cartao_entrar"):
            utilizadores = L.utilizadores()
            rotulos = [f"{u['nome']} · {u['perfil']}" for u in utilizadores]
            escolha = st.selectbox("Entrar como", rotulos)
            if st.button("Entrar", type="primary", width="stretch"):
                st.session_state.utilizador = utilizadores[rotulos.index(escolha)]["id_utilizador"]
                st.session_state.pagina = "lista"
                st.rerun()
            html("<p class='mini' style='margin-top:8px'>Versão de demonstração: sem palavra-passe.</p>")
        st.write("")
        if st.button("Repor dados de teste", type="tertiary"):
            preparar_bd(repor=True)
            st.toast("Dados de teste repostos.")
