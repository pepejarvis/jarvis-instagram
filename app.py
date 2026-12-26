import os

import requests
from flask import Flask, request

app = Flask(__name__)

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "jarvis_ops_16")
INSTAGRAM_TOKEN = os.getenv("INSTAGRAM_TOKEN", "")
API_VERSION = os.getenv("INSTAGRAM_API_VERSION", "v27.0")
MODO_SIMULACAO = os.getenv("MODO_SIMULACAO", "true").lower() == "true"

def jarvis_responde(mensagem):
    texto = mensagem.lower()

    if "urgente" in texto:
        return "Jarvis aqui. Entendi que é urgente, vou avisar o senhor Ismael assim que ele voltar."

    return "Jarvis aqui, o senhor Ismael está ocupado, depois ele fala com você, ok?"

def enviar_resposta(destinatario_id, texto):
    if MODO_SIMULACAO or not INSTAGRAM_TOKEN:
        print(f"[SIMULAÇÃO] Para {destinatario_id}: {texto}", flush=True)
        return

    url = f"https://graph.instagram.com/{API_VERSION}/me/messages"
    resposta = requests.post(
        url,
        headers={"Authorization": f"Bearer {INSTAGRAM_TOKEN}"},
        json={
            "recipient": {"id": destinatario_id},
            "message": {"text": texto},
        },
        timeout=10,
    )
    print("Envio:", resposta.status_code, resposta.text, flush=True)

@app.route("/", methods=["GET"])
def inicio():
    return "Jarvis online, senhor.", 200

@app.route("/webhook", methods=["GET"])
def verificar():
    if request.args.get("hub.verify_token") == VERIFY_TOKEN:
        return request.args.get("hub.challenge", ""), 200
    return "Token inválido", 403

@app.route("/webhook", methods=["POST"])
def receber():
    dados = request.get_json(silent=True) or {}

    for entry in dados.get("entry", []):
        for evento in entry.get("messaging", []):
            mensagem = evento.get("message", {})
            if not mensagem or mensagem.get("is_echo"):
                continue

            texto = mensagem.get("text", "")
            remetente = evento.get("sender", {}).get("id", "")
            if texto and remetente:
                enviar_resposta(remetente, jarvis_responde(texto))

    return "OK", 200

if __name__ == "__main__":
    porta = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=porta)