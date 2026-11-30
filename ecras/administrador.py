"""
ECRÃ DO ADMINISTRADOR · Gerir contas (UC07)
Lista as contas e permite criar novas, com o perfil certo.
"""
import streamlit as st

import logica as L
from ecras.estilo import avisar, cabecalho_tabela, html, mostrar_aviso, titulo_seccao


def mostrar(utilizador):
    st.markdown("## Gerir contas")
    html("<p class='sub'>Criar contas e atribuir perfis.</p>")
    mostrar_aviso()

    larguras = [0.6, 2, 2.6, 1.4, 1.4]
    cabecalho_tabela(["#", "Nome", "Email", "Perfil", "Departamento"], larguras)
    for u in L.utilizadores():
        with st.container(key=f"linha_{u['id_utilizador']}"):
            c = st.columns(larguras, vertical_alignment="center")
            c[0].write(u["id_utilizador"])
            c[1].write(u["nome"])
            c[2].write(u["email"])
            c[3].write(u["perfil"])
            c[4].write(u["departamento"] or "")

    st.write("")
    with st.container(key="cartao_conta"):
        titulo_seccao("Nova conta")
        with st.form("form_conta", border=False, clear_on_submit=True):
            c1, c2 = st.columns(2)
            nome = c1.text_input("Nome *")
            email = c2.text_input("Email *")
            c3, c4 = st.columns(2)
            perfil = c3.selectbox("Perfil *", L.PERFIS)
            departamento = c4.selectbox("Departamento", L.DEPARTAMENTOS)
            if st.form_submit_button("Criar conta", type="primary"):
                try:
                    L.criar_conta(nome, email, perfil, departamento)
                    avisar(f"Conta de {nome} criada ({perfil}).")
                    st.rerun()
                except L.ErroRegra as erro:
                    st.error(str(erro))
