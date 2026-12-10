import streamlit as st
import requests
import time
import auth
import pandas as pd
import re

# ==========================================
# 1. CONFIGURAÇÃO DA PÁGINA E ESTADOS
# ==========================================
st.set_page_config(page_title="Envio B.I. - Dashboard Web", layout="wide", page_icon="online-analytical.png")

# Inicia o banco de dados de segurança e executa migrations se necessário
auth.iniciar_db()

TOKEN = "aa44a61baa7cf0ff8c1e7a2d46807fb4932ec091faccbb4ec5561b885e9bba34"
DIAS_SEMANA = {0: "Seg", 1: "Ter", 2: "Qua", 3: "Qui", 4: "Sex", 5: "Sáb", 6: "Dom"}

# Garante a persistência da tela atual na memória do Streamlit para evitar resets indesejados
if "tela_atual" not in st.session_state:
    st.session_state.tela_atual = "📋 Relatórios Cadastrados"

# ==========================================
# 2. FUNÇÕES DE COMUNICAÇÃO
# ==========================================
# Mudamos para ler a URL_BASE dinamicamente de dentro do session_state
def buscar_dados():
    if "url_ngrok" not in st.session_state or not st.session_state.url_ngrok:
        return None
    try:
        req = requests.get(f"{st.session_state.url_ngrok}/dados", params={"token": TOKEN}, timeout=5)
        return req.json() if req.status_code == 200 else None
    except:
        return None

def salvar_dados(novos_dados):
    if "url_ngrok" not in st.session_state or not st.session_state.url_ngrok:
        return False
    try:
        res = requests.post(f"{st.session_state.url_ngrok}/salvar_dados", json={"token": TOKEN, "dados": novos_dados})
        return res.status_code == 200
    except:
        return False

def buscar_feriados():
    if "url_ngrok" not in st.session_state or not st.session_state.url_ngrok:
        return None
    try:
        req = requests.get(f"{st.session_state.url_ngrok}/feriados", params={"token": TOKEN}, timeout=5)
        return req.json() if req.status_code == 200 else None
    except:
        return None

def gerenciar_feriado(payload):
    if "url_ngrok" not in st.session_state or not st.session_state.url_ngrok:
        return False
    try:
        payload_completo = {"token": TOKEN, **payload}
        res = requests.post(f"{st.session_state.url_ngrok}/gerenciar_feriado", json=payload_completo, timeout=5)
        return res.status_code == 200
    except:
        return False

# ==========================================
# 3. SISTEMA DE LOGIN SEGURO
# ==========================================
def tela_login():
    if 'logged_in' not in st.session_state: 
        st.session_state['logged_in'] = False
    if 'user_data' not in st.session_state: 
        st.session_state['user_data'] = {}

    if st.session_state['logged_in']:
        user_email = st.session_state['user_data'].get('email', 'Usuario')
        user_name = st.session_state['user_data'].get('nome', 'Usuário')
        user_class = st.session_state['user_data'].get('classe', 'user').lower()
        
        with st.sidebar:
            st.info(f"👤 **{user_name}**\n\n📧 {user_email}\n\nNível: {user_class.upper()}")
            st.divider()
            if st.button("🔓 Sair / Logout", use_container_width=True):
                st.session_state.clear() 
                st.rerun()
        return True

    # --- TELA DE LOGIN ---
    st.markdown("<br><br><h1 style='text-align: center;'> Envio B.I. - Acesso Restrito 🔐</h1>", unsafe_allow_html=True)
    
    usuarios_existentes = auth.listar_usuarios()
    if not usuarios_existentes:
        st.warning("⚠️ O banco de dados está vazio. O primeiro login preenchido abaixo será registrado como o Administrador Master.")

    c1, c2, c3 = st.columns([1, 1.5, 1])
    with c2:
        container = st.container(border=True)
        container.subheader("Credenciais")
        email_input = container.text_input("Email")
        senha_input = container.text_input("Senha", type="password")

        if container.button("Entrar", type="primary", use_container_width=True):
            if not usuarios_existentes and email_input and senha_input:
                auth.cadastrar_usuario("Administrador Master", email_input, senha_input, "ADM")
                st.success("Administrador Master criado! Faça login novamente para entrar.")
                time.sleep(2)
                st.rerun()
            else:
                dados_usuario = auth.verificar_login(email_input, senha_input)
                if dados_usuario:
                    if not dados_usuario.get('ativo', True):
                        container.error("Este usuário está inativo. Contate o administrador.")
                    else:
                        st.session_state['user_data'] = dados_usuario
                        st.session_state['email_usuario'] = dados_usuario.get('email')
                        st.session_state['logged_in'] = True
                        st.success("Acesso Permitido!")
                        time.sleep(0.5)
                        st.rerun()
                else:
                    container.error("Email ou Senha incorretos.")
                
    return False

# ==========================================
# 4. PAINEL WEB (SÓ RODA SE O LOGIN FOR TRUE)
# ==========================================
if tela_login():
    
    # --- CONEXÃO OCULTA EM SEGUNDO PLANO ---
    if "url_ngrok" not in st.session_state:
        st.session_state.url_ngrok = "https://these-underfoot-radar.ngrok-free.dev"
        
    URL_BASE = st.session_state.url_ngrok

    dados_matriz = buscar_dados()
    user_name = st.session_state['user_data'].get('nome', 'Usuário')

    if dados_matriz is None:
        st.error("❌ Conexão perdida com a Matriz. Verifique se o robô local está rodando e se a URL do Ngrok na barra lateral está correta.")
    else:
        # --- BARRA LATERAL CONFIGURADA (GLOBAL) ---
        st.sidebar.title("🤖 Controle Mestre")
        navegador_escolhido = st.sidebar.radio("🌐 Navegador da Automação:", ["Chrome", "Firefox"], horizontal=True)
        st.sidebar.divider()
        
        if st.sidebar.button("⚡ Forçar Envio de TUDO", type="primary", use_container_width=True):
            with st.sidebar.spinner("Enviando comando..."):
                try:
                    payload = {"token": TOKEN, "comando": "tudo", "usuario": user_name, "navegador": navegador_escolhido.lower()}
                    res = requests.post(f"{URL_BASE}/disparar_robo", json=payload, timeout=3)
                except:
                    st.sidebar.error("Matriz não respondeu.")

        # --- MENU DE NAVEGAÇÃO INTERNO VIA SIDEBAR E STATE (LIBERADO PARA TODOS) ---
        st.sidebar.markdown("### 🗺️ Menu de Navegação")
        lista_abas = [
            "📋 Relatórios Cadastrados",
            "➕ Cadastrar Novo Relatório",
            "📜 Monitorar Logs",
            "📅 Feriados",
            "👥 Controle de Usuarios",
            "💀🔌 Controle Matriz"
        ]
            
        # Garante que o index reflita sempre o estado correto da memória
        if st.session_state.tela_atual not in lista_abas:
            st.session_state.tela_atual = lista_abas[0]
            
        escolha_aba = st.sidebar.radio(
            "Ir para a tela:", 
            options=lista_abas, 
            index=lista_abas.index(st.session_state.tela_atual)
        )
        st.session_state.tela_atual = escolha_aba

        st.divider()

        # ==========================================
        # RENDERIZAÇÃO ISOLADA DAS TELAS (IF/ELIF)
        # ==========================================

        # === TELA 0: GERENCIAR E EDITAR ===
        if st.session_state.tela_atual == "📋 Relatórios Cadastrados":
            st.subheader("Gerenciar Relatórios")
            col_busca, col_fila = st.columns([1.5, 2.5])

            with col_busca:
                termo_busca = st.text_input("🔍 Pesquisar por Título, Grupo ou Destinatário...", "").lower()

            with col_fila:
                with st.container(border=True):
                    st.markdown("**🚀 Gerador de Fila de Envio**")
                    grupos_existentes = sorted(list(set([r.get('group', 'SEM GRUPO').strip() for r in dados_matriz if r.get('group')])))
                    grupos_selecionados = st.multiselect("Adicionar Grupos inteiros:", grupos_existentes, placeholder="Ex: COMERCIAL, DIRETORIA")
                    
                    nomes_relatorios = {i: f"{r.get('title', 'Sem Título')} [{r.get('group', '')}]" for i, r in enumerate(dados_matriz)}
                    relatorios_selecionados = st.multiselect("Adicionar Relatórios avulsos:", list(nomes_relatorios.keys()), format_func=lambda x: nomes_relatorios[x], placeholder="Escolha relatórios específicos...")
                    
                    indices_fila = [i for i, r in enumerate(dados_matriz) if r.get('group', '').strip() in grupos_selecionados]
                    indices_fila.extend(relatorios_selecionados)
                    indices_fila = list(set(indices_fila))
                    
                    if st.button(f"📤 Enviar Fila ({len(indices_fila)} relatórios)", type="primary", use_container_width=True, disabled=len(indices_fila)==0):
                        with st.spinner("Transmitindo fila..."):
                            enviado_ok = False
                            try:
                                payload = {
                                    "token": TOKEN,
                                    "comando": "lote",
                                    "indices": indices_fila,
                                    "usuario": user_name,
                                    "navegador": navegador_escolhido.lower()
                                }
                                res = requests.post(f"{URL_BASE}/disparar_robo", json=payload, timeout=15)
                                if res.status_code == 200:
                                    enviado_ok = True
                                else:
                                    st.error(f"A Matriz recusou o comando (Status {res.status_code}).")
                            except requests.exceptions.Timeout:
                                st.error("Tempo esgotado (15s): a Matriz demorou para responder.")
                            except Exception as e:
                                st.error(f"Erro ao conectar à Matriz: {e}")

                        # Fica FORA do try/except para não disparar o bloco de erro
                        if enviado_ok:
                            st.success("Fila enviada!")
                            time.sleep(1.5)
                            st.rerun()

            st.divider()

            for idx, relatorio in enumerate(dados_matriz):
                texto_relatorio = f"{relatorio.get('title','')} {relatorio.get('group','')} {relatorio.get('destination','')}".lower()
                if termo_busca and termo_busca not in texto_relatorio: continue
                
                with st.container(border=True):
                    col_info, col_dias, col_acoes = st.columns([4, 2, 2])
                    with col_info:
                        st.markdown(f"#### **{relatorio.get('title', 'Sem Título')}**")
                        st.caption(f"**Grupo:** {relatorio.get('group', '')} | **Aba:** {relatorio.get('keyword', '-')} | **Destino:** {relatorio.get('destination', '')}")
                    with col_dias:
                        st.caption("**Horários:** " + ", ".join(relatorio.get("times", [])))
                        status_ativo = relatorio.get("active", True)
                        novo_status = st.checkbox("Ativado", value=status_ativo, key=f"active_{idx}")
                        if novo_status != status_ativo:
                            dados_matriz[idx]["active"] = novo_status
                            salvar_dados(dados_matriz)
                            st.rerun()
                            
                    with col_acoes:
                        btn_c1, btn_c2 = st.columns(2)
                        with btn_c1:
                            if st.button("🚀", key=f"run_{idx}", use_container_width=True):
                                try:
                                    payload = {"token": TOKEN, "comando": "individual", "index": idx, "usuario": user_name, "navegador": navegador_escolhido.lower()}
                                    requests.post(f"{URL_BASE}/disparar_robo", json=payload, timeout=3)
                                    st.toast("Disparo iniciado!")
                                except:
                                    st.error("Erro.")
                        with btn_c2:
                            if st.button("🗑️", key=f"del_{idx}", use_container_width=True):
                                dados_matriz.pop(idx)
                                salvar_dados(dados_matriz)
                                st.rerun()

                    with st.expander("✏️ Editar Configurações"):
                        ed_col1, ed_col2 = st.columns(2)
                        with ed_col1:
                            e_tit = st.text_input("Título", value=relatorio.get('title', ''), key=f"etit_{idx}")
                            e_url = st.text_input("Link PowerBI", value=relatorio.get('url', ''), key=f"eurl_{idx}")
                            e_key = st.text_input("Aba PowerBI (Keyword)", value=relatorio.get('keyword', ''), key=f"ekey_{idx}")
                            e_dest = st.text_input("Destinatário Whats", value=relatorio.get('destination', ''), key=f"edest_{idx}")
                        with ed_col2:
                            e_grup = st.text_input("Grupo", value=relatorio.get('group', ''), key=f"egrup_{idx}")
                            e_dias = st.multiselect("Dias da Semana", options=list(DIAS_SEMANA.keys()), format_func=lambda x: DIAS_SEMANA[x], default=relatorio.get("days", []), key=f"edias_{idx}")
                            e_horas = st.text_input("Horários", value=", ".join(relatorio.get("times", [])), key=f"ehoras_{idx}")
                            
                        if st.button("💾 Salvar Alterações", type="secondary", key=f"save_{idx}"):
                            dados_matriz[idx].update({'title': e_tit, 'url': e_url, 'keyword': e_key, 'destination': e_dest, 'group': e_grup, 'days': e_dias, 'times': [h.strip() for h in e_horas.split(",") if h.strip()]})
                            salvar_dados(dados_matriz)
                            st.success("Editado!")
                            st.rerun()

        # === TELA 1: CADASTRAR NOVO RELATÓRIO ===
        elif st.session_state.tela_atual == "➕ Cadastrar Novo Relatório":
            st.subheader("➕ Cadastro de Novo Relatório")
            with st.form("form_cadastro", clear_on_submit=True):
                col_c1, col_c2 = st.columns(2)
                
                with col_c1:
                    novo_titulo = st.text_input("Título do Relatório", placeholder="Ex: VOLUME LUBRAX")
                    nova_url = st.text_input("Link do Power BI", placeholder="https://app.powerbi.com/...")
                    nova_keyword = st.text_input("Palavra-chave (Gemini)", placeholder="Ex: VOLUME")
                    novo_destino = st.text_input("Destinatário", placeholder="Ex: Diretoria")
                    
                with col_c2:
                    novo_admin = st.text_input("Administrador do Grupo", placeholder="Ex: Alinhamentos BI")
                    novo_grupo = st.text_input("Grupo (Categorização)", placeholder="Ex: DIRETORIA")
                    dias_selecionados = st.multiselect("Dias de Execução", options=list(DIAS_SEMANA.keys()), format_func=lambda x: DIAS_SEMANA[x], default=[0, 1, 2, 3, 4])
                    horas_input = st.text_input("Horários (ex: 08:00, 12:30)", placeholder="08:00, 12:30")
                
                if st.form_submit_button("➕ Salvar Novo Relatório", type="primary"):
                    if not novo_titulo or not nova_url or not novo_destino:
                        st.error("Preencha Título, Link e Destinatário.")
                    else:
                        lista_horas = [h.strip() for h in horas_input.split(",") if h.strip()]
                        dados_matriz.append({"title": novo_titulo, "url": nova_url, "keyword": nova_keyword, "destination": novo_destino, "admin": novo_admin, "group": novo_grupo, "active": True, "days": dias_selecionados, "times": lista_horas, "last_run": {}})
                        if salvar_dados(dados_matriz): 
                            st.success("Cadastrado!")
                            st.rerun()

        # === TELA 2: MONITORAR LOGS ===
        elif st.session_state.tela_atual == "📜 Monitorar Logs":
            st.subheader("📜 Relatório de Atividades e Tarefas")
            st.info("Histórico estruturado de execução do robô na máquina Matriz.")
            
            col_btn, _ = st.columns([1, 3])
            with col_btn:
                if st.button("🔄 Carregar / Atualizar Logs", use_container_width=True):
                    try:
                        resp = requests.get(f"{URL_BASE}/logs", params={"token": TOKEN}, timeout=5)
                        if resp.status_code == 200:
                            st.session_state["historico_logs"] = resp.json().get("logs", "")
                        else:
                            st.error("Erro ao buscar logs da matriz.")
                    except Exception as e:
                        st.error(f"Falha ao comunicar com a Matriz: {e}")

            if "historico_logs" in st.session_state and st.session_state["historico_logs"].strip():
                logs_puros = st.session_state["historico_logs"]
                linhas = logs_puros.strip().split('\n')
                dados_tabela = []
                
                usuario_atual_memoria = "Sistema (Automático)" 

                for linha in linhas:
                    if not linha.strip(): continue

                    match_data = re.search(r'(\d{4}-\d{2}-\d{2}\s\d{2}:\d{2}:\d{2}|\d{2}/\d{2}\s\d{2}:\d{2}:\d{2})', linha)
                    if match_data:
                        data_hora = match_data.group(1)
                        mensagem = linha.replace(data_hora, '').strip(' -[]|')
                    else:
                        data_hora = "Sem data"
                        mensagem = linha.strip()

                    msg_lower = mensagem.lower()
                    
                    if "operador:" in msg_lower:
                        match = re.search(r'operador:\s*([^|]+)', mensagem, re.IGNORECASE)
                        if match:
                            nome_operador = match.group(1).strip()
                            if "sistema" not in nome_operador.lower():
                                usuario_atual_memoria = nome_operador

                    usuario_da_linha = usuario_atual_memoria

                    if "encerrando" in msg_lower or "finalizado" in msg_lower or "fim do processamento" in msg_lower:
                        usuario_atual_memoria = "Sistema (Automático)"

                    status = "Info ℹ️"
                    if "erro" in msg_lower or "falha" in msg_lower or "inesperadamente" in msg_lower:
                        status = "Erro ❌"
                    elif "concluído" in msg_lower or "sucesso" in msg_lower or "ok." in msg_lower or "limpo" in msg_lower:
                        status = "Concluído ✅"
                    elif "iniciando" in msg_lower or "recebida" in msg_lower or "preparar" in msg_lower or "disparando" in msg_lower:
                        status = "Iniciado 🚀"

                    dados_tabela.append({
                        "Data/Hora": data_hora,
                        "Usuário Comando": usuario_da_linha,
                        "Tarefa": mensagem,
                        "Status da Tarefa": status
                    })

                if dados_tabela:
                    df_logs = pd.DataFrame(dados_tabela)
                    
                    def padronizar_data(d):
                        if d == "Sem data": return d
                        data_curta = d.split(" ")[0]
                        if "-" in data_curta:
                            p = data_curta.split("-")
                            if len(p) == 3: return f"{p[2]}/{p[1]}"
                        return data_curta
                        
                    df_logs['Apenas_Data'] = df_logs['Data/Hora'].apply(padronizar_data)
                    
                    dias_disponiveis = ["Todos"] + df_logs['Apenas_Data'].unique().tolist()
                    usuarios_disponiveis = ["Todos"] + df_logs['Usuário Comando'].unique().tolist()
                    
                    col_filtro_dia, col_filtro_user, _ = st.columns([1, 1, 2])
                    
                    with col_filtro_dia:
                        dia_selecionado = st.selectbox("📅 Filtrar por Dia", dias_disponiveis)
                        
                    with col_filtro_user:
                        user_selecionado = st.selectbox("👤 Filtrar por Usuário", usuarios_disponiveis)

                    df_filtrado = df_logs.copy()
                    if dia_selecionado != "Todos":
                        df_filtrado = df_filtrado[df_filtrado['Apenas_Data'] == dia_selecionado]
                    if user_selecionado != "Todos":
                        df_filtrado = df_filtrado[df_filtrado['Usuário Comando'] == user_selecionado]

                    df_filtrado = df_filtrado.drop(columns=['Apenas_Data'])
                    st.dataframe(df_filtrado, use_container_width=True, hide_index=True)

                    import unicodedata

                    def limpar_texto_csv(texto):
                        if not isinstance(texto, str): return texto
                        texto_sem_acento = ''.join(c for c in unicodedata.normalize('NFD', texto) if unicodedata.category(c) != 'Mn')
                        texto_limpo = re.sub(r'[^\x20-\x7E]', '', texto_sem_acento)
                        return texto_limpo.strip()

                    df_exportar = df_filtrado.copy()
                    for col in df_exportar.columns:
                        df_exportar[col] = df_exportar[col].apply(limpar_texto_csv)

                    csv = df_exportar.to_csv(index=False, sep=';', encoding='utf-8-sig')
                    
                    nome_arquivo = f"logs_{dia_selecionado.replace('/', '-')}"
                    if user_selecionado != "Todos":
                        nome_arquivo += f"_{user_selecionado.replace(' ', '')}"
                        
                    st.download_button(
                        label="📥 Exportar Relatório Filtrado (CSV)",
                        data=csv,
                        file_name=f"{nome_arquivo}.csv",
                        mime="text/csv",
                        type="primary"
                    )

        # === TELA 3: GESTÃO DE FERIADOS ===
        elif st.session_state.tela_atual == "📅 Feriados":
            st.subheader("📅 Gestão de Feriados e Datas Bloqueadas")
            st.info("Em datas com bloqueio ativo, o robô suspende os envios automáticos e manuais.")

            col_top1, _ = st.columns([1, 3])
            with col_top1:
                if st.button("🔄 Atualizar Lista", use_container_width=True):
                    st.rerun()

            with st.form("form_feriado", clear_on_submit=True):
                st.markdown("**➕ Cadastrar ou Atualizar Data**")
                c_f1, c_f2, c_f3 = st.columns([1.2, 2.3, 1.5])
                with c_f1:
                    data_feriado = st.date_input("Data", format="DD/MM/YYYY")
                with c_f2:
                    desc_feriado = st.text_input("Descrição", placeholder="Ex: Emenda / Recesso / Feriado")
                with c_f3:
                    tipo_feriado = st.selectbox("Tipo", ["Nacional", "Estadual", "Municipal", "Empresa / Recesso"])

                if st.form_submit_button("💾 Salvar Feriado", type="primary"):
                    if not desc_feriado.strip():
                        st.error("Informe a descrição do feriado.")
                    else:
                        ok = gerenciar_feriado({
                            "acao": "salvar",
                            "data": data_feriado.strftime("%Y-%m-%d"),
                            "descricao": desc_feriado.strip(),
                            "tipo": tipo_feriado,
                            "ativo": 1
                        })
                        if ok:
                            st.success("Feriado salvo com sucesso!")
                            time.sleep(0.5)
                            st.rerun()
                        else:
                            st.error("Erro ao salvar feriado na Matriz.")

            st.divider()

            feriados_lista = buscar_feriados()
            if feriados_lista is None:
                st.warning("Não foi possível carregar os feriados da Matriz.")
            elif len(feriados_lista) == 0:
                st.info("Nenhum feriado cadastrado no CSV.")
            else:
                filtro_tipo = st.selectbox(
                    "Filtrar por tipo:",
                    ["Todos"] + sorted(list(set(f.get("tipo", "Outros") for f in feriados_lista)))
                )

                for idx, fer in enumerate(feriados_lista):
                    if filtro_tipo != "Todos" and fer.get("tipo") != filtro_tipo:
                        continue

                    data_iso = fer.get("data", "")
                    partes = data_iso.split("-")
                    data_br = f"{partes[2]}/{partes[1]}/{partes[0]}" if len(partes) == 3 else data_iso

                    with st.container(border=True):
                        col_d, col_info, col_ativo, col_del = st.columns([1.5, 4, 1.5, 1])
                        with col_d:
                            st.markdown(f"**{data_br}**")
                            st.caption(fer.get("tipo", ""))
                        with col_info:
                            st.markdown(fer.get("descricao", ""))
                        with col_ativo:
                            ativo_atual = bool(fer.get("ativo", True))
                            novo_ativo = st.checkbox("Ativo", value=ativo_atual, key=f"fer_ativo_{data_iso}_{idx}")
                            if novo_ativo != ativo_atual:
                                gerenciar_feriado({
                                    "acao": "salvar",
                                    "data": data_iso,
                                    "descricao": fer.get("descricao", ""),
                                    "tipo": fer.get("tipo", "Nacional"),
                                    "ativo": 1 if novo_ativo else 0
                                })
                                st.rerun()
                        with col_del:
                            if st.button("🗑️", key=f"fer_del_{data_iso}_{idx}", use_container_width=True):
                                gerenciar_feriado({
                                    "acao": "excluir",
                                    "data": data_iso
                                })
                                st.rerun()

        # === TELA 4: GESTÃO DE USUÁRIOS ===
        elif st.session_state.tela_atual == "👥 Controle de Usuarios":
            st.subheader("👥 Gerenciamento de Usuários")
            sub_abas = st.tabs(["🆕 Cadastrar Usuário", "✏️ Editar / Inativar / Resetar"])
            
            with sub_abas[0]:
                with st.form("cadastro_novo_usuario_completo", clear_on_submit=True):
                    c_nome = st.text_input("Nome Completo")
                    c_email = st.text_input("E-mail corporativo")
                    c_senha = st.text_input("Senha Inicial", type="password")
                    c_classe = st.selectbox("Perfil de Acesso", ["user", "ADM"])
                    
                    if st.form_submit_button("💾 Salvar Novo Usuário"):
                        if c_nome and c_email and c_senha:
                            if c_email.lower().strip() in auth.listar_usuarios():
                                st.error("❌ Erro: Este e-mail já está cadastrado no sistema.")
                            else:
                                if auth.cadastrar_usuario(c_nome, c_email, c_senha, c_classe):
                                    st.success("🎉 Usuário criado com sucesso!")
                                    time.sleep(1)
                                    st.rerun()
                        else:
                            st.warning("Preencha todos os campos.")

            with sub_abas[1]:
                usuarios_lista = auth.listar_usuarios_detalhes() 
                if usuarios_lista:
                    opcoes_usuarios = {u['email']: f"{u['email']} (Permissão: {u['classe']})" for u in usuarios_lista}
                    user_sel_email = st.selectbox("Selecione o usuário para gerenciar:", list(opcoes_usuarios.keys()), format_func=lambda x: opcoes_usuarios[x])
                    
                    dados_sel = next(item for item in usuarios_lista if item["email"] == user_sel_email)
                    
                    with st.form("form_edicao_usuario"):
                        st.markdown(f"### Editando Perfil: {dados_sel['email']}")
                        
                        ed_nome = st.text_input("Alterar Nome", value=dados_sel.get('nome', ''))
                        ed_email = st.text_input("Alterar E-mail", value=dados_sel.get('email', ''))
                        ed_classe = st.selectbox("Alterar Perfil", ["user", "ADM"], index=0 if dados_sel.get('classe') == 'user' else 1)
                        ed_ativo = st.checkbox("Usuário Ativo", value=bool(dados_sel.get('ativo', 1)))
                        
                        st.markdown("---")
                        nova_senha_reset = st.text_input("Forçar Nova Senha", type="password")
                        
                        if st.form_submit_button("💾 Aplicar Modificações"):
                            if not ed_nome or not ed_email:
                                st.error("Nome e E-mail não podem ficar vazios.")
                            else:
                                auth.atualizar_usuario_completo(dados_sel['email'], ed_nome, ed_email, ed_classe, 1 if ed_ativo else 0)
                                if nova_senha_reset:
                                    auth.redefinir_senha_usuario(ed_email, nova_senha_reset)
                                st.success("✅ Cadastro atualizado!")
                                time.sleep(1)
                                st.rerun()
                else:
                    st.info("Nenhum usuário cadastrado para exibir.")

        # === TELA 5: CONTROLE DA MATRIZ ===
        elif st.session_state.tela_atual == "💀🔌 Controle Matriz":
            st.markdown("### ⚙️ Centro de Controle da Matriz")
            st.write("Gerenciamento crítico de energia e conexões remotas.")
            
            st.markdown("---")
            nova_url = st.text_input(
                "🌐 Atualizar URL do Ngrok da Matriz:", 
                value=st.session_state.url_ngrok,
                placeholder="https://xxx.ngrok-free.dev"
            ).strip().rstrip('/')
            
            if nova_url != st.session_state.url_ngrok:
                st.session_state.url_ngrok = nova_url
                st.rerun()
            st.markdown("---")
            
            col1, col2 = st.columns(2)
            
            with col1:
                with st.container(border=True):
                    st.markdown("####  ❌💻 Servidor & Ngrok")
                    st.caption("Encerra a automação e o túnel de conexão.")
                    if st.button("Desligar Servidor Matriz", use_container_width=True, type="secondary"):
                        try:
                            requests.post(f"{URL_BASE}/desligar_servidor", json={"token": TOKEN}, timeout=2)
                            st.warning("⏳ Comando enviado com sucesso!")
                        except:
                            st.warning("⏳ Comando disparado (Conexão cortada).")

            with col2:
                with st.container(border=True):
                    st.markdown("#### 💀🔌 Máquina Física (Windows)")
                    st.caption("Desliga o computador host imediatamente.")
                    if st.button("DESLIGAR WINDOWS AGORA", use_container_width=True, type="primary"):
                        try:
                            requests.post(f"{URL_BASE}/desligar_maquina", json={"token": TOKEN}, timeout=2)
                            st.error("💀 O Windows iniciará o desligamento em instantes.")
                        except:
                            st.error("💀 Comando disparado (Conexão cortada).")
            
            st.info("💡 **Dica:** O desligamento da máquina física é irreversível. Certifique-se de salvar todas as planilhas abertas na Matriz antes de prosseguir.")
            
            st.divider()
            
            st.markdown("### 🔑 Credenciais e Login Manual")
            st.write("Abra o navegador fisicamente na máquina matriz para ler o QR Code ou logar.")

            navegador_escolhido_manual = st.radio("🌐 Selecione o Navegador da Automação:", ["Firefox", "Chrome"], horizontal=True, key="nav_manual")

            col_wpp, col_pbi = st.columns(2)
            
            with col_wpp:
                if st.button("💬 Logar WhatsApp", use_container_width=True):
                    payload = {"token": TOKEN, "site": "whatsapp", "navegador": navegador_escolhido_manual.lower()}
                    requests.post(f"{URL_BASE}/abrir_site", json=payload)
                    st.info("Navegador aberto na Matriz.")
                    
            with col_pbi:
                if st.button("📊 Logar Power BI", use_container_width=True):
                    payload = {"token": TOKEN, "site": "powerbi", "navegador": navegador_escolhido_manual.lower()}
                    requests.post(f"{URL_BASE}/abrir_site", json=payload)
                    st.info("Navegador aberto na Matriz.")
