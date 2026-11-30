
from flask import Flask, request, jsonify
from flask_cors import CORS
from google import genai
import os

app = Flask(__name__)
CORS(app)

api_key = os.environ.get("GEMINI_API_KEY")

if api_key:
    client = genai.Client(api_key=api_key)
else:
    client = None


@app.route("/", methods=["GET"])
def inicio():
    return "KIRON AI - CEREBRO ONLINE!"


@app.route("/chat", methods=["POST"])
def chat():
    try:
        if client is None:
            return jsonify({
                "erro": "Chave GEMINI_API_KEY não configurada no servidor."
            }), 500

        dados = request.get_json(silent=True) or {}
        mensagem = dados.get("mensagem", "")

        if not isinstance(mensagem, str) or not mensagem.strip():
            return jsonify({"erro": "Mensagem vazia"}), 400

        resposta = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=mensagem
        )

        return jsonify({
            "resposta": resposta.text or "Não consegui gerar uma resposta."
        })

    except Exception:
        app.logger.exception("ERRO AO CONVERSAR COM O GEMINI")
        return jsonify({
            "erro": "Não foi possível responder. Verifique os logs do servidor."
        }), 500


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
