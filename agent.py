# agent_app.py

from agno.agent import Agent
from agno.models.openai import OpenAIChat 
from agno.tools.tavily import TavilyTools
from agno.db.sqlite import SqliteDb 
from transcription_reader import TranscriptionReaderTool

from dotenv import load_dotenv
load_dotenv()

# --- LÓGICA AUXILIAR PARA FERRAMENTAS ---
from pathlib import Path 

PASTA_VIDEOS = Path("videos") # Caminho base para listar criadores


def list_available_creators() -> str:
    """
    Lista todos os nomes dos criadores de conteúdo disponíveis (nomes das subpastas)
    para modelagem. O Agente deve usar esta Tool para questionar o usuário.
    """
    if not PASTA_VIDEOS.exists():
        return "ERRO: A pasta de vídeos não foi encontrada."
        
    creators = [
        d.name 
        for d in PASTA_VIDEOS.iterdir() 
        if d.is_dir() and not d.name.startswith('.')
    ]
    
    if not creators:
        return "AVISO: Nenhuma subpasta de criador encontrada."
        
    return f"Criadores disponíveis: {', '.join(creators)}"


def get_creator_transcriptions(creator_name: str) -> str:
    """
    Busca todas as transcrições salvas para um criador específico (Ex: 'jeffnippard').
    O Agente deve usar esta Tool após o usuário escolher o criador a ser modelado.

    Args:
        creator_name: O nome exato do criador.
        
    Returns:
        O conteúdo das transcrições formatado em Markdown.
    """
    # Esta função chama a lógica robusta que você criou em transcription_reader.py
    return TranscriptionReaderTool(creator_name)

import os
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

db = SqliteDb(
    db_file="tmp/copywriter_storage.db",
)

# --- 2. CRIAÇÃO DO AGENTE ---
copywriter = Agent(
    id="copywriter-agent",
    model=OpenAIChat(id="gpt-5-nano"), 
    name="copywriter",
    db=db, 

    add_history_to_context=True,
    num_history_runs=3,

    tools=[
        TavilyTools(),
        list_available_creators, # Nova Tool para listar modelos
        get_creator_transcriptions # Nova Tool para buscar o conteúdo
    ],

    debug_mode=True,
    instructions=open("prompts/copywriter.md", encoding='utf-8').read()
)


# --- 3. EXECUÇÃO DO SERVIDOR (AGENTOS) ---
from agno.os import AgentOS

agent_os = AgentOS(
    name="Agente Copywriter",
    agents=[copywriter]
)


app = agent_os.get_app()

if __name__ == "__main__":
    agent_os.serve(app="agent:app", host="0.0.0.0", port=7777, reload=True)
