"""
ESTILO E PEÇAS COMUNS DOS ECRÃS
- CSS com as cores dos wireframes (roxo #5B2A86, lilás #F3EEF8, bordas #D9CCE8)
- ir(): muda de página
- topo(): barra roxa com «HelpDesk», o nome do utilizador e o botão Sair
- badge(), contador(), titulo_seccao(): pequenos blocos de HTML reutilizados
"""
import streamlit as st

ROXO = "#5B2A86"
ESCURO = "#2A1240"
LILAS = "#F3EEF8"
BORDA = "#D9CCE8"

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&display=swap');
html, body, .stApp, .stApp p, .stApp label, .stApp input, .stApp textarea, .stApp button {{
    font-family: 'DM Sans', 'Segoe UI', sans-serif;
}}
.stApp {{ background: #FAF8FC; color: {ESCURO}; }}

/* esconder o que é do Streamlit e não faz parte da nossa app */
header[data-testid="stHeader"], #MainMenu, footer, [data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"], [data-testid="stToolbar"] {{ display: none !important; }}
.block-container {{ padding-top: 1.5rem; max-width: 1250px; }}

/* barra de topo roxa */
.st-key-topo {{ background: {ROXO}; border-radius: 14px; padding: 12px 24px; margin-bottom: 10px; }}
.st-key-topo p {{ color: #fff !important; margin: 0; }}
.logo {{ display: inline-block; border: 2px solid #fff; color: #fff; font-weight: 700;
         padding: 5px 16px; border-radius: 4px; letter-spacing: .3px; }}
.st-key-topo button {{ background: transparent !important; border: 2px solid #fff !important; }}
.st-key-topo button * {{ color: #fff !important; font-weight: 700 !important; }}

/* cartões brancos com borda lilás */
[class*="st-key-cartao"] {{ background: #fff; border: 1.5px solid {BORDA}; border-radius: 12px;
                            padding: 18px 22px; }}

/* títulos e textos */
h1, h2, h3 {{ color: {ESCURO} !important; font-family: 'DM Sans', 'Segoe UI', sans-serif !important; }}
.titulo-seccao {{ color: {ROXO}; font-weight: 700; font-size: 1.1rem; margin: 0 0 6px 0; }}
.sub {{ color: #6B6378; font-size: .95rem; margin-top: -6px; }}
.mini {{ color: #6B6378; font-size: .85rem; }}

/* estado do incidente */
.badge {{ display: inline-block; border: 1.5px solid {ROXO}; color: {ROXO}; border-radius: 999px;
          padding: 1px 12px; font-size: .85rem; font-weight: 500; background: #fff; white-space: nowrap; }}
.badge-Resolvido, .badge-Realizado {{ background: {LILAS}; }}
.badge-Não {{ border-color: #C0392B; color: #C0392B; }}
.badge-Alta {{ border-color: #F28C28; color: #B85F0B; }}

/* contadores do dashboard */
.contador {{ background: #fff; border: 1.5px solid {BORDA}; border-left: 6px solid {ROXO};
             border-radius: 10px; padding: 12px 18px; }}
.contador b {{ display: block; font-size: 2rem; color: {ROXO}; line-height: 1.1; }}
.contador span {{ color: #6B6378; }}

/* tabelas feitas à mão (uma linha = um container) */
.st-key-cabecalho {{ background: {LILAS}; border-bottom: 2px solid {ROXO}; padding: 8px 6px;
                       border-radius: 6px 6px 0 0; }}
.th {{ color: {ROXO}; font-weight: 700; }}
[class*="st-key-linha"] {{ border-bottom: 1px solid #E6DDF0; padding: 4px 0; }}

/* aviso lilás tracejado (como nos wireframes) */
.aviso {{ background: {LILAS}; border: 1.5px dashed {BORDA}; border-radius: 10px; padding: 10px 16px; }}

/* botões secundários: brancos com contorno escuro */
button[kind="secondary"], [data-testid="stBaseButton-secondary"] {{
    border: 1.5px solid {ESCURO} !important; font-weight: 600 !important; }}
button[kind="primary"], [data-testid="stBaseButton-primary"] {{ font-weight: 700 !important; }}
</style>
"""


def aplicar_css():
    st.markdown(CSS, unsafe_allow_html=True)


def html(texto):
    st.markdown(texto, unsafe_allow_html=True)


def ir(pagina, incidente=None, acao=None):
    """Muda de página. Ex.: ir("detalhe", incidente=3)"""
    st.session_state.pagina = pagina
    st.session_state.incidente = incidente
    st.session_state.acao = acao
    st.rerun()


def avisar(texto):
    """Guarda uma mensagem de sucesso para mostrar no próximo ecrã."""
    st.session_state.mensagem = texto


def mostrar_aviso():
    if st.session_state.get("mensagem"):
        html(f'<div class="aviso">✓ {st.session_state.mensagem}</div>')
        st.write("")
        st.session_state.mensagem = None


def topo(utilizador):
    with st.container(key="topo"):
        esquerda, direita, sair = st.columns([6, 4, 1], vertical_alignment="center")
        esquerda.markdown('<span class="logo">HelpDesk</span>', unsafe_allow_html=True)
        direita.markdown(
            f'<p style="text-align:right">{utilizador["nome"]} · {utilizador["perfil"]}</p>', unsafe_allow_html=True
        )
        if sair.button("Sair", key="sair"):
            st.session_state.clear()
            st.rerun()


def badge(texto):
    classe = str(texto).split()[0]   # «Não realizado» -> badge-Não
    return f'<span class="badge badge-{classe}">{texto}</span>'


def contador(numero, texto):
    return f'<div class="contador"><b>{numero}</b><span>{texto}</span></div>'


def titulo_seccao(texto):
    html(f'<p class="titulo-seccao">{texto}</p>')


def cabecalho_tabela(colunas, larguras):
    with st.container(key="cabecalho"):
        partes = st.columns(larguras, vertical_alignment="center")
        for parte, nome in zip(partes, colunas):
            parte.markdown(f'<span class="th">{nome}</span>', unsafe_allow_html=True)
