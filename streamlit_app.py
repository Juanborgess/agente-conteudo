import streamlit as st
import requests
import json
from urllib.parse import quote
import os

# --- 1. CONFIGURAÇÃO DE INFRAESTRUTURA E ESTILO ---

# URL do Backend (Porta 7777 que o seu AgentOS está usando)
AGENT_API_URL = "http://localhost:7777/agent_pdf"

# Configuração da Página
st.set_page_config(
    layout="wide", 
    page_title="Agente Copywriter RAG"
)

# Injeção de CSS Customizado (Para o visual Dark/Roxo)
st.markdown("""
<style>
/* 1. Título e Cores de Destaque */
h1 {
    color: #BB86FC; 
    text-align: center;
    font-size: 2.2em;
}
/* 2. Estilo do Botão CTA */
div.stButton > button {
    background-color: #6C30A8;
    color: white;
    font-weight: bold;
    border-radius: 8px;
    border: 1px solid #BB86FC;
    padding: 10px 20px;
    width: 100%;
}
div.stButton > button:hover {
    background-color: #BB86FC;
    border-color: #FFFFFF;
}
/* 3. Área de Texto e Fundo */
textarea, .stTextInput > div > div > input {
    background-color: #1e1e2d !important;
    border: 1px solid #BB86FC;
    color: white !important;
}
</style>
""", unsafe_allow_html=True)


# --- 2. LAYOUT E INTERFACE ---

# Usamos colunas para centralizar o conteúdo
col1, col2, col3 = st.columns([1, 4, 1])

with col2:
    st.title("✍️ Agente Copywriter: Geração Rápida de Reels")
    st.markdown("Especializado em ganchos e retenção | Conexão com AgentOS.")
    st.markdown("---")

    # Campo de Input e Botão
    pergunta = st.text_area(
        "💬 Seu Prompt de Conteúdo:",
        placeholder="Ex: Crie um roteiro para TikTok sobre a importância de dormir 8 horas, modelando o estilo do criador 'jeffnippard'."
    )

    btn_gerar = st.button("🚀 GERAR ROTEIRO (Chamar Agente)")
    
    st.markdown("---")
    st.subheader("Resultado do Agente:")
    output_area = st.empty() # Área onde a resposta será exibida


# --- 3. LÓGICA DE CONEXÃO E REQUISIÇÃO ---

if btn_gerar and pergunta:
    output_area.info("Processando... O Agente está pensando e pesquisando o roteiro.")
    
    try:
        # Codifica a pergunta para ser segura na URL
        pergunta_codificada = quote(pergunta) 
        
        # Constrói a URL final (API espera o parâmetro 'pergunta' na URL)
        final_url = f"{AGENT_API_URL}?pergunta={pergunta_codificada}"
        
        # Envia a requisição POST
        response = requests.post(final_url)
        
        if response.status_code == 200:
            data = response.json()
            
            # Exibe o resultado final do Agente em Markdown (que aceita quebras de linha)
            output_area.markdown(data.get("message", "Resposta sem conteúdo."))
            
        else:
            # Lida com erros de servidor (Ex: 500)
            output_area.error(f"ERRO {response.status_code}: Falha no servidor do Agente.")
            st.error(response.text)
            
    except requests.exceptions.ConnectionError:
        output_area.error("ERRO: O servidor AgentOS (http://localhost:7777) está offline. Por favor, inicie o Terminal 1.")
    
    except Exception as e:
        output_area.error(f"Ocorreu um erro inesperado: {e}")