import os
import sys
import json
from pathlib import Path
from dotenv import load_dotenv

# --- VARIÁVEIS GLOBAIS E SETUP DE API ---
load_dotenv()

WHISPER_TIPO = None
api_client = None

try:
    from openai import OpenAI
    groq_key = os.getenv("GROQ_API_KEY")
    if groq_key and groq_key.strip():
        try:
            api_base_url = "https://api.groq.com/openai/v1"
            api_client = OpenAI(api_key=groq_key.strip(), base_url=api_base_url)
            WHISPER_TIPO = "groq_api"
        except Exception as client_err:
            print(f"[ERRO] Erro ao criar cliente Groq: {str(client_err)}")
            sys.exit(1)
    else:
        print("[ERRO] GROQ_API_KEY nao encontrada no arquivo .env!")
        print("[INFO] Configure no arquivo .env: GROQ_API_KEY=sua_chave")
        print("[INFO] Obtenha sua chave em: https://console.groq.com/keys")
        sys.exit(1)
except ImportError:
    print("[ERRO] Biblioteca 'openai' nao instalada!")
    print("[INFO] Instale com: pip install openai")
    sys.exit(1)

if WHISPER_TIPO == "groq_api":
    print("[OK] Usando API da Groq com whisper-large-v3-turbo")

try:
    from moviepy import VideoFileClip
except ImportError:
    print("[ERRO] A biblioteca 'moviepy' nao esta instalada!")
    print("[INFO] Instale com: pip install moviepy")
    sys.exit(1)


# --- FUNÇÕES DE MANIPULAÇÃO DE ÁUDIO/VÍDEO ---

def extrair_audio_do_video(caminho_video: str, pasta_audio: str = "audio_temp") -> str:
    """
    Extrai o áudio de um arquivo de vídeo e salva como arquivo WAV.
    
    Args:
        caminho_video: Caminho para o arquivo de vídeo
        pasta_audio: Pasta onde o áudio será salvo temporariamente
    
    Returns:
        Caminho para o arquivo de áudio extraído
    """
    os.makedirs(pasta_audio, exist_ok=True)
    
    nome_arquivo = Path(caminho_video).stem
    caminho_audio = os.path.join(pasta_audio, f"{nome_arquivo}.wav")
    
    print(f"Extraindo áudio de: {os.path.basename(caminho_video)}")
    
    try:
        video = VideoFileClip(caminho_video)
        
        if video.audio is None:
            video.close()
            raise ValueError("O vídeo não contém faixa de áudio!")
        
        audio = video.audio
        
        audio.write_audiofile(
            caminho_audio,
            codec='pcm_s16le'
        )
        
        audio.close()
        video.close()
        
        if not os.path.exists(caminho_audio):
            raise FileNotFoundError(f"Falha ao criar arquivo de áudio: {caminho_audio}")
        
        print(f"[OK] Áudio extraído: {os.path.basename(caminho_audio)}")
        return caminho_audio
        
    except Exception as e:
        raise Exception(f"Erro ao extrair áudio: {str(e)}")


def transcrever_audio(caminho_audio: str) -> str:
    """
    Transcreve um arquivo de áudio usando a API da Groq com whisper-large-v3-turbo.
    
    Args:
        caminho_audio: Caminho para o arquivo de áudio
    
    Returns:
        Texto transcrito
    """
    global api_client
    
    if not os.path.exists(caminho_audio):
        raise FileNotFoundError(f"Arquivo de áudio não encontrado: {caminho_audio}")
    
    print(f"Transcrevendo áudio usando API da Groq (whisper-large-v3-turbo)...")
    
    try:
        with open(caminho_audio, "rb") as audio_file:
            transcript = api_client.audio.transcriptions.create(
                model="whisper-large-v3-turbo",
                file=audio_file,
                language="pt"
            )
            texto_transcrito = transcript.text
        
        if not texto_transcrito or texto_transcrito.strip() == "":
            print("[AVISO] A transcrição está vazia. O áudio pode estar sem fala ou muito baixo.")
        
        print(f"[OK] Transcrição concluída!")
        return texto_transcrito
        
    except Exception as e:
        raise Exception(f"Erro ao transcrever áudio: {str(e)}")


# --- FUNÇÕES DE LOTE (BATCH) E LIMPEZA ---

def limpar_pasta_transcricoes(pasta_saida: str = "transcricoes"):
    """Apaga todos os arquivos na pasta de transcrições."""
    if os.path.exists(pasta_saida):
        for arquivo in os.listdir(pasta_saida):
            caminho_arquivo = os.path.join(pasta_saida, arquivo)
            if os.path.isfile(caminho_arquivo):
                os.remove(caminho_arquivo)
                print(f"[INFO] Arquivo removido: {arquivo}")
        print(f"[OK] Pasta '{pasta_saida}' limpa!")
    else:
        print(f"[INFO] Pasta '{pasta_saida}' não existe, será criada.")


def processar_videos(pasta_videos: str = "videos", pasta_saida: str = "transcricoes"):
    """Processa todos os vídeos, extrai o áudio e gera transcrições em JSON."""
    
    if not os.path.exists(pasta_videos):
        print(f"[ERRO] A pasta '{pasta_videos}' não foi encontrada!")
        return
    
    print(f"[INFO] Limpando pasta de transcrições...")
    limpar_pasta_transcricoes(pasta_saida)
    
    os.makedirs(pasta_saida, exist_ok=True)
    
    extensoes_video = [".mp4", ".avi", ".mov", ".mkv", ".flv", ".wmv", ".webm", ".m4v"]
    transcricoes_por_criador = {}
    arquivos_video = []
    
    for root, dirs, files in os.walk(pasta_videos):
        for arquivo in files:
            extensao = Path(arquivo).suffix.lower()
            if extensao in extensoes_video:
                caminho_completo = os.path.join(root, arquivo)
                caminho_relativo = os.path.relpath(caminho_completo, pasta_videos)
                partes_caminho = Path(caminho_relativo).parts
                nome_criador = partes_caminho[0] if len(partes_caminho) > 1 else "desconhecido"
                arquivos_video.append((caminho_completo, nome_criador))
    
    if not arquivos_video:
        print(f"[ERRO] Nenhum arquivo de vídeo encontrado na pasta '{pasta_videos}' e suas subpastas!")
        return
    
    print(f"[INFO] Encontrados {len(arquivos_video)} arquivo(s) de vídeo para processar.\n")
    
    for i, (caminho_video, nome_criador) in enumerate(arquivos_video, 1):
        print(f"\n{'='*60}")
        print(f"Processando vídeo {i}/{len(arquivos_video)}: {os.path.basename(caminho_video)}")
        print(f"Criador: {nome_criador}")
        print(f"{'='*60}")
        
        try:
            caminho_audio = extrair_audio_do_video(caminho_video)
            transcricao = transcrever_audio(caminho_audio)
            
            if nome_criador not in transcricoes_por_criador:
                transcricoes_por_criador[nome_criador] = []
            
            transcricoes_por_criador[nome_criador].append({
                "video": os.path.basename(caminho_video),
                "transcricao": transcricao
            })
            
            print(f"[OK] Transcrição concluída para: {os.path.basename(caminho_video)}")
            
            if os.path.exists(caminho_audio):
                os.remove(caminho_audio)
            
        except Exception as e:
            print(f"[ERRO] Erro ao processar {os.path.basename(caminho_video)}:")
            print(f"  Detalhes: {str(e)}")
            continue
    
    # Salvar transcrições em arquivos JSON
    print(f"\n{'='*60}")
    print("[INFO] Salvando transcrições em arquivos JSON...")
    for nome_criador, transcricoes in transcricoes_por_criador.items():
        arquivo_json = os.path.join(pasta_saida, f"{nome_criador}.json")
        with open(arquivo_json, "w", encoding="utf-8") as f:
            json.dump(transcricoes, f, ensure_ascii=False, indent=2)
        print(f"[OK] Transcrições do criador '{nome_criador}' salvas em: {arquivo_json}")
    
    pasta_audio = "audio_temp"
    if os.path.exists(pasta_audio) and not os.listdir(pasta_audio):
        os.rmdir(pasta_audio)
    
    print(f"\n{'='*60}")
    print("[OK] Processamento concluído!")
    print(f"{'='*60}")


# --- EXECUÇÃO ---
if __name__ == "__main__":
    print("="*60)
    print("TRANSCRITOR DE VÍDEOS COM GROQ WHISPER")
    print("="*60)
    
    try:
        processar_videos()
    except KeyboardInterrupt:
        print("\n\n[INFO] Processamento interrompido pelo usuário.")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n[ERRO FATAL] O script foi encerrado: {str(e)}")
        sys.exit(1)