from flask import Flask, request, jsonify
from flask_cors import CORS
from google import genai
import os

app = Flask(__name__)
CORS(app)

# Chave do Gemini guardada no servidor
client = genai.Client(
    api_key=os.environ.get("GEMINI_API_KEY")
)

@app.route("/", methods=["GET"])
def inicio():
    return "KIRON AI - CEREBRO ONLINE!"

@app.route("/chat", methods=["POST"])
def chat():
    try:
        dados = request.get_json()
        mensagem = dados.get("mensagem", "")

        if not mensagem.strip():
            return jsonify({"erro": "Mensagem vazia"}), 400

        resposta = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=mensagem
        )

        return jsonify({
            "resposta": resposta.text
        })

        except Exception as erro:
        app.logger.exception("ERRO AO CONVERSAR COM O GEMINI")
        return jsonify({
            "erro": "Não foi possível responder. Verifique o servidor."
        }), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))

