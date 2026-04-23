# app.py
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from threading import Thread
from bot import run_bot, trade_log, trade_log_lock, bot_running, bot_running_lock

app = Flask(__name__)
CORS(app)


@app.route("/")
def index():
    return render_template("starter-page.html")


@app.route("/bot-status")
def bot_status():
    """Frontend'in bot durumunu sorgulayabileceği endpoint."""
    with bot_running_lock:
        running = bot_running
    return jsonify({"running": running})


@app.route("/start-bot", methods=["POST"])
def start_bot():
    # Zaten çalışıyor mu kontrol et
    with bot_running_lock:
        if bot_running:
            return jsonify({"message": "⚠️ Bot zaten çalışıyor."}), 409

    config = request.get_json()
    if not config:
        return jsonify({"message": "❌ Geçersiz yapılandırma."}), 400

    print("[CONFIG ALINDI]", {k: v for k, v in config.items() if "key" not in k.lower() and "secret" not in k.lower()})

    thread = Thread(target=run_bot, args=(config,), daemon=True)
    thread.start()
    return jsonify({"message": "✅ Bot arka planda başlatıldı."})


@app.route("/trade-log")
def get_trade_log():
    with trade_log_lock:
        log_copy = list(trade_log)
    return jsonify(log_copy)


if __name__ == "__main__":
    app.run(debug=True)
