"""
HELPDESK — Grupo 3
Ponto de entrada da aplicação. Para abrir: duplo clique em iniciar.bat

Como funciona:
  1. Prepara a base de dados (na primeira vez cria-a com os dados de teste).
  2. Se ninguém entrou, mostra o ecrã de entrada.
  3. Se já entrou, mostra a barra de topo e o ecrã do perfil dessa pessoa.
"""
import streamlit as st

import logica as L
from bd.db import preparar_bd
from ecras import administrador, colaborador, entrar, responsavel, tecnico
from ecras.estilo import aplicar_css, topo

st.set_page_config(page_title="HelpDesk", page_icon="🛠️", layout="wide")
aplicar_css()
preparar_bd()

# Que ecrã mostrar a cada perfil
ECRAS_POR_PERFIL = {
    "Colaborador": colaborador,
    "Técnico": tecnico,
    "Responsável": responsavel,
    "Administrador": administrador,
}

if "utilizador" not in st.session_state:
    entrar.mostrar()
else:
    utilizador = L.utilizador(st.session_state.utilizador)
    topo(utilizador)
    ECRAS_POR_PERFIL[utilizador["perfil"]].mostrar(utilizador)
