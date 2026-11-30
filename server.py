from flask import Flask, request, jsonify
from flask_cors import CORS
from google import genai
from google.genai import types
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
    - Apresente as respostas por escrito e em português brasileiro.

    Se for um documento:
    - Leia o texto visível.
    - Explique as informações importantes.

    Se for uma fotografia:
    - Descreva os elementos visíveis.
    - Identifique objetos e detalhes relevantes.
    - Não invente informações que não consegue confirmar.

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
            "erro": "Não consegui analisar a imagem. Verifique os logs do servidor."
        }), 500


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
