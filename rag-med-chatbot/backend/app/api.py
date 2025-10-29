"""
app.py
------
Flask app factory for MedGuide Chatbot.
- Defines routes
- Uses retriever for /api/chat
"""

from flask import Flask, send_from_directory, jsonify, request
from pathlib import Path
from backend.app.services.retriever import retrieve
from backend.app.services.generator import generate_reply



def create_app(FRONTEND_DIR):
    """Flask app factory."""
    app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")

    # ---------------------
    # Routes
    # ---------------------
    @app.route("/")
    def index():
        """Serve main page."""
        return send_from_directory(FRONTEND_DIR, "index.html")

    @app.route("/api/chat", methods=["POST"])
    def chat():
        user_msg = request.json.get("message", "").strip()

        if not user_msg:
            return jsonify({"reply": "Please enter a message."})

        try:
            top_chunks = retrieve(user_msg, top_k=3)
            reply = generate_reply(user_msg, top_chunks)
        except Exception as e:
            return jsonify({"reply": f"Error: {str(e)}"})

        return jsonify({"reply": reply})
    return app
