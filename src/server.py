import json
import os
from flask import Flask, jsonify, request, send_from_directory, render_template_string
from datetime import datetime

app = Flask(__name__)

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_FILE = os.path.join(BASE_DIR, "memory/knowledge_base/mission_log.json")
STATE_FILE = os.path.join(BASE_DIR, "memory/knowledge_base/mission_state.json")

@app.route("/")
def index():
    with open(os.path.join(BASE_DIR, "claw_dashboard.html"), "r") as f:
        return f.read()

@app.route("/api/state")
def get_state():
    state = {}
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            state = json.load(f)
    
    logs = []
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r") as f:
            logs = json.load(f)[-50:] # Last 50 items
            
    return jsonify({
        "system": state,
        "logs": logs[::-1]
    })

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.json
    message = data.get("message")
    # In a full implementation, this would trigger an agent interruption
    # For now, we'll log it as a "User Command"
    print(f"🎮 USER COMMAND: {message}")
    return jsonify({"status": "received", "response": "Command acknowledged by Mission Control."})

if __name__ == "__main__":
    app.run(port=5000, debug=True)
