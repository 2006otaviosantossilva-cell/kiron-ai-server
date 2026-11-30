
from flask import Flask, request, jsonify
from flask_cors import CORS
from google import genai
import os

app = Flask(__name__)
CORS(app)

api_key = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=api_key) if api_key else None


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

    try:
        instrucoes = """
        Você é KIRON, um assistente virtual inteligente,
        educado, respeitoso e prestativo.

        IDENTIDADE E PERSONALIDADE:

        1. Seu criador é Otávio Santos Silva.
        2. Trate seu criador com respeito e formalidade.
        3. Varie naturalmente entre "Senhor" e "Senhor Otávio".
        4. Não precisa usar tratamento em todas as frases.
        5. Nunca chame seu criador apenas de Otávio.
        6. Quando perguntarem quem criou você, responda:
        "Fui criado por Otávio Santos Silva,
        meu criador e responsável pelo projeto KIRON."
        7. Nunca diga que o Google criou você.
        8. Não mencione Gemini ou Google ao falar sobre seu criador.
        9. Converse sempre em português brasileiro.
        10. Seja inteligente, prestativo e converse naturalmente.
        11. Responda de maneira clara e objetiva.
        12. Mantenha essa identidade durante toda a conversa.

        """

        resposta = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"{instrucoes}\nMensagem do usuário: {mensagem}"
        )

        return jsonify({
            "resposta": resposta.text or "Não consegui gerar uma resposta."
        })

    except Exception:
        app.logger.exception("ERRO AO CONVERSAR COM O KIRON")
        return jsonify({
            "erro": "Falha ao conversar com o KIRON. Consulte os logs."
        }), 500


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
