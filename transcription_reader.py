import json
from pathlib import Path
import os

# A pasta onde suas transcrições foram salvas pelo transcripter.py
TRANSCRICOES_DIR = Path("transcricoes")

def TranscriptionReaderTool(creator_name: str) -> str:
    """
    Busca o arquivo JSON de um criador específico e retorna todas as transcrições 
    de seus vídeos em um único formato Markdown.
    
    Args:
        creator_name: O nome exato do criador (que é o nome da subpasta e do arquivo JSON).
        
    Returns:
        Uma string formatada em Markdown contendo todas as transcrições.
    """
    
    # Validação de segurança para evitar path traversal
    creator_name = creator_name.strip()
    if not creator_name or '/' in creator_name or '\\' in creator_name:
        return f"ERRO: Nome do criador inválido: '{creator_name}'"
    
    # 1. Constrói o caminho para o arquivo JSON
    json_path = TRANSCRICOES_DIR / f"{creator_name}.json"
    
    if not json_path.exists():
        return f"ERRO: O arquivo de transcrição para '{creator_name}' não foi encontrado em {json_path}."
    
    # 2. Lê o conteúdo do arquivo JSON com tratamento de erros
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        return f"ERRO: O arquivo JSON está malformado. Detalhes: {e}"
    except IOError as e:
        return f"ERRO: Falha ao ler o arquivo: {e}"
    
    # 3. Formata as transcrições em uma string Markdown
    if not isinstance(data, list) or not data:
        return f"AVISO: O arquivo '{json_path.name}' está vazio ou não contém a lista esperada."
        
    output_parts = []
    
    for i, item in enumerate(data):
        transcription_text = item.get("transcricao", "TRANSCRIÇÃO AUSENTE")
        video_name = item.get("video", "N/A")
        
        # Constrói o formato Markdown solicitado
        output_parts.append(f"### Transcrição {i + 1} - Vídeo: {video_name}")
        output_parts.append(f"{transcription_text}")
        
        # Adiciona separador entre as transcrições
        if i < len(data) - 1:
            output_parts.append("---")
            
    # Retorna o resultado final
    return "\n".join(output_parts)