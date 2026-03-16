from flask import Flask, jsonify
import json
import os
from datetime import datetime

app = Flask(__name__)

# Paths
REVENUE_FILE = "data/revenue_stats.json"
LOG_FILE = "memory/knowledge_base/mission_log.json"
ENGINE_STATE = "data/engine_state.json"

def get_json_data(path, default=None):
    if os.path.exists(path):
        with open(path, 'r') as f:
            return json.load(f)
    return default or {}

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Returns revenue and click statistics."""
    stats = get_json_data(REVENUE_FILE, {"total_clicks": 0, "conversions": 0, "estimated_revenue": 0.0})
    # Remove history from basic stats for brevity
    if "history" in stats:
        del stats["history"]
    return jsonify(stats)

@app.route('/api/logs', methods=['GET'])
def get_logs():
    """Returns the last 20 mission logs."""
    logs = get_json_data(LOG_FILE, [])
    return jsonify(logs[-20:])

@app.route('/api/mission', methods=['GET'])
def get_mission():
    """Returns current mission status, stage, and blockers."""
    # We can peek into the last log entry to get current stage/blocker
    logs = get_json_data(LOG_FILE, [])
    if logs:
        last_log = logs[-1]
        return jsonify({
            "stage": last_log.get("stage"),
            "blocker": last_log.get("data", {}).get("blocker"),
            "timestamp": last_log.get("timestamp")
        })
    return jsonify({"error": "No mission data found"})

@app.route('/api/full', methods=['GET'])
def get_full_status():
    """Unified endpoint for the dashboard."""
    stats = get_json_data(REVENUE_FILE)
    logs = get_json_data(LOG_FILE, [])
    
    current = {"stage": "Unknown", "blocker": "None"}
    if logs:
        current["stage"] = logs[-1].get("stage")
        current["blocker"] = logs[-1].get("data", {}).get("blocker")

    return jsonify({
        "status": "online",
        "current": current,
        "metrics": {
            "clicks": stats.get("total_clicks", 0),
            "orders": stats.get("conversions", 0),
            "revenue": stats.get("estimated_revenue", 0.0)
        },
        "recent_logs": logs[-10:]
    })

if __name__ == '__main__':
    print("🚀 Maziwa API Server starting on http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
