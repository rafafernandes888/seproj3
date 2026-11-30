import streamlit as st

st.set_page_config(page_title="HelpDesk", page_icon="🛠️")

# Lista provisória: vai ser trocada pela tabela utilizador da base de dados (parte do Ricardo)
utilizadores = [
    {"nome": "Ana Silva", "perfil": "Colaborador"},
    {"nome": "Rui Costa", "perfil": "Responsável"},
    {"nome": "Marta Teixeira", "perfil": "Técnico"},
]

# Barra lateral: escolher com quem se entra (sem palavra-passe)
with st.sidebar:
    st.title("🛠️ HelpDesk")
    opcoes = [f"{u['nome']} ({u['perfil']})" for u in utilizadores]
    escolha = st.selectbox("Entrar como", opcoes)
    utilizador = utilizadores[opcoes.index(escolha)]

st.header(f"Olá, {utilizador['nome']}")
st.write(f"Perfil: {utilizador['perfil']}")