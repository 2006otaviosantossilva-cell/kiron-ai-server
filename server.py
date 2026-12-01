
from flask import Flask, request, jsonify
from flask_cors import CORS
from google import genai
from google.genai import types
from urllib.parse import quote
import requests
import os

app = Flask(__name__)
CORS(app)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key else None

MODELO = "gemini-3.5-flash-lite"


@app.route("/", methods=["GET"])
def inicio():
    return "KIRON AI - CEREBRO ONLINE!"


# ==========================================
# CHAT DO KIRON
# ==========================================

@app.route("/chat", methods=["POST"])
def chat():

    if client is None:
        return jsonify({
            "erro": "Chave GEMINI_API_KEY não configurada."
        }), 500

    dados = request.get_json(silent=True) or {}
    mensagem = dados.get("mensagem", "")

    if not isinstance(mensagem, str) or not mensagem.strip():
        return jsonify({"erro": "Mensagem vazia."}), 400

    instrucoes = """
    Você é KIRON, um assistente virtual inteligente,
    educado, respeitoso e prestativo.

    Seu criador é Otávio Santos Silva.
    Trate seu criador com respeito.
    Varie naturalmente entre Senhor e Senhor Otávio.
    Nunca diga que o Google criou você.
    Converse em português brasileiro.
    Responda de maneira clara e objetiva.
    """

    try:
        resposta = client.models.generate_content(
            model=MODELO,
            contents=f"{instrucoes}\nMensagem: {mensagem}"
        )

        return jsonify({
            "resposta": resposta.text or "Não consegui responder."
        })

    except Exception:
        app.logger.exception("ERRO NO CHAT")

        return jsonify({
            "erro": "Falha ao conversar com o KIRON."
        }), 500


# ==========================================
# ANALISE DE IMAGENS COM GEMINI
# ==========================================

@app.route("/analisar-imagem", methods=["POST"])
def analisar_imagem():

    if client is None:
        return jsonify({
            "erro": "Chave GEMINI_API_KEY não configurada."
        }), 500

    arquivo = request.files.get("imagem")

    if arquivo is None:
        return jsonify({
            "erro": "Nenhuma imagem foi enviada."
        }), 400

    mime_type = arquivo.mimetype or ""

    if mime_type not in [
        "image/jpeg",
        "image/png",
        "image/webp",
        "image/heic",
        "image/heif"
    ]:
        return jsonify({
            "erro": "Formato de imagem não permitido."
        }), 400

    imagem_bytes = arquivo.read()

    if not imagem_bytes:
        return jsonify({
            "erro": "A imagem está vazia."
        }), 400

    pergunta = request.form.get(
        "pergunta",
        "Analise esta imagem e explique o que aparece nela."
    )

    instrucoes = """
    Você é KIRON IMAGE INTELLIGENCE.

    Seu trabalho é analisar imagens enviadas pelo usuário.

    Se for uma atividade escolar:
    - Leia o enunciado.
    - Identifique as perguntas.
    - Resolva cada questão.
    - Explique o raciocínio.
    - Apresente as respostas em português brasileiro.

    Se for um documento:
    - Leia o texto visível.
    - Explique as informações importantes.

    Se for uma fotografia:
    - Descreva os elementos visíveis.
    - Identifique objetos e detalhes relevantes.
    - Não invente informações.

    Seu criador é Otávio Santos Silva.
    Trate-o com respeito.
    Varie naturalmente entre Senhor e Senhor Otávio.

    Responda sempre em português brasileiro.
    """

    try:
        parte_imagem = types.Part.from_bytes(
            data=imagem_bytes,
            mime_type=mime_type
        )

        resposta = client.models.generate_content(
            model=MODELO,
            contents=[
                instrucoes + "\nPedido do usuário: " + pergunta,
                parte_imagem
            ]
        )

        return jsonify({
            "resposta": resposta.text or
            "Não consegui interpretar esta imagem."
        })

    except Exception:
        app.logger.exception("ERRO AO ANALISAR IMAGEM")

        return jsonify({
            "erro": "Não consegui analisar a imagem."
        }), 500


# ==========================================
# PESQUISA REVERSA COM GOOGLE LENS
# ==========================================

@app.route("/pesquisar-imagem", methods=["POST"])
def pesquisar_imagem():

    arquivo = request.files.get("imagem")

    if arquivo is None:
        return jsonify({
            "erro": "Envie uma imagem para pesquisar."
        }), 400

    mime_type = arquivo.mimetype or ""

    if mime_type not in [
        "image/jpeg",
        "image/png",
        "image/webp"
    ]:
        return jsonify({
            "erro": "Envie uma imagem JPG, PNG ou WEBP."
        }), 400

    imagem_bytes = arquivo.read()

    if not imagem_bytes:
        return jsonify({
            "erro": "A imagem está vazia."
        }), 400

    username = os.environ.get("BRIGHTDATA_USERNAME")
    password = os.environ.get("BRIGHTDATA_PASSWORD")
    host = os.environ.get(
        "BRIGHTDATA_HOST",
        "brd.superproxy.io"
    )
    port = os.environ.get("BRIGHTDATA_PORT", "33335")

    if not username or not password:
        return jsonify({
            "erro": "Credenciais da Bright Data não configuradas."
        }), 500

    usuario_url = quote(username, safe="")
    senha_url = quote(password, safe="")

    proxy = (
        f"http://{usuario_url}:{senha_url}@{host}:{port}"
    )

    proxies = {
        "http": proxy,
        "https": proxy
    }

    url = "https://lens.google.com/v3/upload"

    try:
        resposta = requests.post(
            url,
            params={
                "brd_json": "1",
                "brd_lens": "visual_matches",
                "hl": "pt-BR"
            },
            files={
                "encoded_image": (
                    arquivo.filename or "imagem.jpg",
                    imagem_bytes,
                    mime_type
                )
            },
            proxies=proxies,
            timeout=90
        )

        resposta.raise_for_status()

        try:
            resultados = resposta.json()

        except ValueError:
            app.logger.error(
                "Resposta do Lens não veio em JSON."
            )

            return jsonify({
                "erro": "O Google Lens retornou um formato inesperado.",
                "tipo_resposta": resposta.headers.get(
                    "Content-Type",
                    "desconhecido"
                )
            }), 502

        return jsonify({
            "sucesso": True,
            "tipo_pesquisa": "visual_matches",
            "resultados": resultados
        })

    except requests.exceptions.Timeout:
        app.logger.exception("TEMPO ESGOTADO NO GOOGLE LENS")

        return jsonify({
            "erro": "A pesquisa demorou demais. Tente novamente."
        }), 504

    except requests.exceptions.RequestException:
        app.logger.exception("ERRO NA PESQUISA REVERSA")

        return jsonify({
            "erro": "Não foi possível realizar a pesquisa reversa."
        }), 502

    except Exception:
        app.logger.exception("ERRO INESPERADO NO GOOGLE LENS")

        return jsonify({
            "erro": "Falha inesperada na pesquisa de imagem."
        }), 500


# ==========================================
# INICIALIZACAO DO SERVIDOR
# ==========================================

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
