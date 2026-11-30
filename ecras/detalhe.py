"""
ECRÃ 3 · DETALHE DO INCIDENTE (usado pelos três perfis)
- Todos veem: cabeçalho, histórico, recolhas/entregas, material e solução.
- O técnico atribuído vê também: «Registar resultado» da recolha/entrega e o formulário «Registar intervenção».
"""
import streamlit as st

import logica as L
from ecras.estilo import badge, html, ir, titulo_seccao


def mostrar(utilizador, id_incidente, texto_voltar):
    inc = L.incidente(id_incidente)
    e_tecnico_atribuido = utilizador["perfil"] == "Técnico" and inc["id_tecnico"] == utilizador["id_utilizador"]
    historico = L.historico(id_incidente)
    n_intervencoes = sum(1 for h in historico if h["perfil"] == "Técnico")

    # ---------- Cabeçalho ----------
    if st.button(f"← {texto_voltar}", type="tertiary"):
        ir("lista")
    html(f"<h2 style='margin:0'>{L.codigo(inc['id_incidente'])} · {inc['titulo']} &nbsp;{badge(inc['estado'])}</h2>")
    html(
        f"<p class='sub'>{inc['colaborador']} · {inc['departamento']} · {inc['categoria']} · "
        f"prioridade {inc['prioridade']} · registado a {L.data_curta(inc['data_hora_registo'])} · "
        f"{n_intervencoes} intervenções · técnico: {inc['tecnico'] or 'por atribuir'}</p>"
    )
    html(f"<p>{inc['descricao']}</p>")

    # ---------- Histórico (esquerda) e Recolhas/entregas (direita) ----------
    esquerda, direita = st.columns([3, 2], gap="medium")

    with esquerda, st.container(key="cartao_historico"):
        titulo_seccao("Histórico")
        for h in historico:
            quando, texto = st.columns([1.3, 3])
            quando.markdown(f"**{L.data_curta(h['data_hora'])}**  \n<span class='mini'>{h['autor']}</span>",
                            unsafe_allow_html=True)
            seta = f" → {badge(h['estado_novo'])}" if h["estado_novo"] else ""
            texto.markdown(f"{h['descricao']}{seta}", unsafe_allow_html=True)

    with direita:
        with st.container(key="cartao_recolhas"):
            titulo_seccao("Recolhas e entregas")
            html(f"<p class='mini'>Necessita recolha do equipamento: <b>{'Sim' if inc['necessita_recolha'] else 'Não'}</b></p>")
            agendamentos = L.agendamentos(id_incidente)
            if not agendamentos:
                html("<p class='mini'>Nada agendado.</p>")
            for ag in agendamentos:
                quando, estado = st.columns([1.4, 2], vertical_alignment="center")
                quando.markdown(f"**{ag['tipo']}**  \n{L.data_curta(ag['data_hora_prevista'])}")
                estado.markdown(badge(ag["estado"]), unsafe_allow_html=True)
                # UC06: o técnico regista o resultado
                if ag["estado"] == "Agendado" and e_tecnico_atribuido:
                    sim, nao = st.columns(2)
                    if sim.button("Realizado", key=f"ok_{ag['id_agendamento']}", type="primary", width="stretch"):
                        L.registar_resultado(ag["id_agendamento"], utilizador["id_utilizador"], True)
                        st.rerun()
                    if nao.button("Não realizado", key=f"nok_{ag['id_agendamento']}", width="stretch"):
                        L.registar_resultado(ag["id_agendamento"], utilizador["id_utilizador"], False)
                        st.rerun()

        materiais = L.materiais(id_incidente)
        if materiais or inc["solucao"]:
            st.write("")
            with st.container(key="cartao_solucao"):
                if materiais:
                    titulo_seccao("Material usado")
                    for m in materiais:
                        html(f"• {m['nome']} · {m['quantidade']}")
                if inc["solucao"]:
                    titulo_seccao("Solução")
                    html(f"<p>{inc['solucao']}</p>")

    # ---------- Formulário do técnico (UC04, UC09, UC10) ----------
    if e_tecnico_atribuido and inc["estado"] != "Resolvido":
        st.write("")
        with st.container(key="cartao_intervencao"):
            titulo_seccao("Registar intervenção")
            with st.form("form_intervencao", clear_on_submit=True, border=False):
                descricao = st.text_area("O que foi feito? *", placeholder="Ex.: Substituição da bateria.")
                c1, c2, c3, c4 = st.columns([1.2, 2, 1.6, 0.8])
                estado_novo = c1.selectbox("Novo estado", ["(manter)", "Em curso", "Resolvido"])
                solucao = c2.text_input("Solução (obrigatória para Resolvido)")
                material = c3.text_input("Material usado (opcional)", placeholder="Ex.: Bateria")
                quantidade = c4.number_input("Qtd.", min_value=1, value=1, step=1)
                recolha = st.checkbox("Necessita recolha do equipamento", value=bool(inc["necessita_recolha"]),
                                      disabled=bool(inc["necessita_recolha"]))
                if st.form_submit_button("Registar intervenção", type="primary"):
                    try:
                        L.registar_intervencao(
                            id_incidente, utilizador["id_utilizador"], descricao,
                            None if estado_novo == "(manter)" else estado_novo,
                            solucao, material, quantidade, recolha,
                        )
                        st.rerun()
                    except L.ErroRegra as erro:
                        st.error(str(erro))
