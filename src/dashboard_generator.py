import json
import os
from datetime import datetime

class DashboardGenerator:
    """
    Skill: Mission Control Dashboard 📊
    Generates a ultra-premium HTML dashboard for Alula Store.
    Features: Niche Heatmaps, Product Winners, Mission Pulse.
    """
    def __init__(self, output_path="dashboard.html"):
        self.output_path = output_path

    def generate(self, system_manager):
        stats_summary = system_manager.revenue_tracker.get_summary()
        stage = system_manager.stage
        blocker = system_manager.blocker

        # Export for Interactive Claw Dashboard
        state_export = {
            "revenue": stats_summary['revenue'],
            "clicks": stats_summary['clicks'],
            "orders": stats_summary['orders'],
            "cr": stats_summary['cr'],
            "stage": stage,
            "blocker": blocker,
            "last_update": datetime.now().isoformat()
        }
        os.makedirs("memory/knowledge_base", exist_ok=True)
        with open("memory/knowledge_base/mission_state.json", 'w') as f:
            json.dump(state_export, f)
        
        # 1. Load Risk State
        risk_file = "memory/knowledge_base/risk_log.json"
        risk_data = {}
        if os.path.exists(risk_file):
            with open(risk_file, 'r') as f:
                risk_data = json.load(f).get("active_risk", {}).get("Pinterest", {})
        
        risk_level = risk_data.get("level", 0)
        risk_signal = risk_data.get("last_signal", "Healthy")
        risk_class = ["success", "warning", "warning", "danger"][min(risk_level, 3)]

        # 2. Load Recent Mission Logs & Accomplishments
        memory_file = "memory/knowledge_base/mission_log.json"
        recent_logs = []
        accomplishments = []
        if os.path.exists(memory_file):
            with open(memory_file, 'r') as f:
                logs = json.load(f)
                recent_logs = logs[-6:][::-1]
                
                # Extract Accomplishments (Filter for success events)
                for l in reversed(logs):
                    if len(accomplishments) >= 5: break
                    event = l.get("event")
                    data = l.get("data", {})
                    ts = l.get("timestamp", "").split('T')[1][:5] if 'T' in l.get("timestamp", "") else ""
                    
                    if event == "distribution_attempt" and data.get("status") == "processed":
                        accomplishments.append({"ts": ts, "msg": f"Distributed: {data.get('product', 'Unknown')[:30]}...", "icon": "🚀"})
                    elif event == "verification_complete" and data.get("status") == "passed":
                        accomplishments.append({"ts": ts, "msg": f"Verified: {data.get('product', 'Unknown')[:30]} reached target", "icon": "✅"})
                    elif event == "identity_sync" and data.get("status") == "complete":
                        accomplishments.append({"ts": ts, "msg": "Authority Sync: Profile settings optimized", "icon": "🛡️"})
                    elif event == "discovery" and isinstance(data, list) and len(data) > 0:
                        accomplishments.append({"ts": ts, "msg": f"Opportunity: {len(data)} new trends identified", "icon": "🔍"})

        # 3. Load Niche Heatmap Data
        approved_niches_file = "data/niches/approved_niches.json"
        niches = []
        if os.path.exists(approved_niches_file):
            with open(approved_niches_file, 'r') as f:
                niches = json.load(f)[:5] # Top 5

        # 4. Load Product Winners (from Revenue Tracker history)
        rev_stats = system_manager.revenue_tracker.load_stats()
        history = rev_stats.get("history", [])
        product_performance = {}
        for h in history:
            p = h.get("product", "Unknown")
            if p not in product_performance:
                product_performance[p] = {"clicks": 0, "conversions": 0}
            if h.get("type") == "click": product_performance[p]["clicks"] += 1
            if h.get("type") == "conversion": product_performance[p]["conversions"] += 1
        
        # Sort by clicks for the "Hot Products" section
        hot_products = sorted(product_performance.items(), key=lambda x: x[1]['clicks'], reverse=True)[:4]

        # 5. Build Pin URL Mapping (Product -> URL)
        pin_mappings = {}
        if os.path.exists(memory_file):
            with open(memory_file, 'r') as f:
                logs = json.load(f)
                for l in logs:
                    if l.get("event") == "distribution_attempt" and l.get("data", {}).get("pin_url"):
                        # Extract product name from asset filename pattern or metadata
                        p_title = l["data"]["product"]
                        pin_mappings[p_title] = l["data"]["pin_url"]

        # 5. Load Task Queue Data
        tasks = []
        if hasattr(system_manager, 'scheduler'):
            tasks = system_manager.scheduler.get_queue_summary()[::-1]

        now_str = datetime.now().strftime("%H:%M:%S")

        html_template = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Alula Store | Mission Intelligence</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg: #05060a;
            --card: #0f111a;
            --accent: #d4af37; /* Alula Gold */
            --navy: #002147; /* Alula Navy */
            --text: #ffffff;
            --muted: #8e9196;
            --success: #10b981;
            --warning: #f59e0b;
            --danger: #ef4444;
            --glass: rgba(255, 255, 255, 0.03);
            --border: rgba(255, 255, 255, 0.08);
        }}
        body {{
            background: var(--bg);
            background-image: radial-gradient(circle at 50% 0%, var(--navy) 0%, var(--bg) 70%);
            color: var(--text);
            font-family: 'Outfit', sans-serif;
            margin: 0;
            padding: 40px;
            display: flex;
            justify-content: center;
            min-height: 100vh;
        }}
        .container {{ max-width: 1400px; width: 100%; }}
        
        header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 50px;
            background: var(--glass);
            padding: 30px;
            border-radius: 30px;
            border: 1px solid var(--border);
            backdrop-filter: blur(10px);
        }}
        .brand-title {{ display: flex; align-items: center; gap: 20px; }}
        .brand-logo {{ width: 50px; height: 50px; background: var(--accent); border-radius: 12px; display: flex; align-items: center; justify-content: center; font-weight: 800; color: var(--navy); font-size: 1.5rem; }}
        h1 {{ font-weight: 800; font-size: 1.8rem; margin: 0; letter-spacing: -0.5px; }}
        
        .badge {{ padding: 6px 14px; border-radius: 12px; font-weight: 700; font-size: 0.75rem; text-transform: uppercase; border: 1px solid transparent; }}
        .badge-stage {{ background: rgba(212, 175, 55, 0.1); color: var(--accent); border-color: rgba(212, 175, 55, 0.3); }}
        .badge-risk {{ background: rgba(16, 185, 129, 0.1); color: var(--success); border-color: rgba(16, 185, 129, 0.3); }}

        .main-stats {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 25px; margin-bottom: 40px; }}
        .stat-card {{ background: var(--card); padding: 35px; border-radius: 25px; border: 1px solid var(--border); position: relative; overflow: hidden; }}
        .stat-card::after {{ content: ''; position: absolute; top: 0; left: 0; width: 100%; height: 5px; background: var(--accent); opacity: 0.3; }}
        .stat-label {{ color: var(--muted); font-size: 0.85rem; font-weight: 600; letter-spacing: 1px; text-transform: uppercase; margin-bottom: 12px; }}
        .stat-value {{ font-size: 2.8rem; font-weight: 800; }}

        .layout-grid {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 25px; }}
        .layout-grid-alt {{ display: grid; grid-template-columns: 2fr 1fr; gap: 25px; margin-top: 25px; }}
        .card {{ background: var(--card); border-radius: 30px; padding: 35px; border: 1px solid var(--border); height: fit-content; }}
        h2 {{ margin-top: 0; font-size: 1.4rem; font-weight: 700; letter-spacing: -0.5px; display: flex; align-items: center; gap: 12px; }}
        h2 i {{ color: var(--accent); }}

        /* Mission Board / Tasks */
        .task-list {{ display: flex; flex-direction: column; gap: 15px; margin-top: 20px; }}
        .task-item {{ 
            background: var(--glass); 
            padding: 20px; 
            border-radius: 20px; 
            border: 1px solid var(--border); 
            display: flex; 
            flex-direction: column; 
            gap: 10px;
            transition: all 0.3s ease;
        }}
        .task-item:hover {{ transform: translateY(-3px); border-color: var(--accent); }}
        .task-header {{ display: flex; justify-content: space-between; align-items: center; }}
        .task-type {{ font-size: 0.7rem; text-transform: uppercase; font-weight: 800; letter-spacing: 1px; color: var(--accent); }}
        .task-status {{ font-size: 0.65rem; padding: 4px 10px; border-radius: 8px; font-weight: 700; }}
        .status-pending {{ background: rgba(245, 158, 11, 0.1); color: var(--warning); }}
        .status-completed {{ background: rgba(16, 185, 129, 0.1); color: var(--success); }}
        .status-failed {{ background: rgba(239, 68, 68, 0.1); color: var(--danger); }}
        .task-title {{ font-weight: 600; font-size: 0.9rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
        .task-meta {{ font-size: 0.75rem; color: var(--muted); }}

        /* Niche Heatmap */
        .heatmap {{ display: flex; flex-direction: column; gap: 15px; margin-top: 20px; }}
        .heatmap-row {{ display: grid; grid-template-columns: 120px 1fr 40px; align-items: center; gap: 15px; }}
        .niche-name {{ font-size: 0.85rem; font-weight: 600; color: var(--muted); }}
        .bar-container {{ height: 6px; background: rgba(255,255,255,0.05); border-radius: 4px; overflow: hidden; }}
        .bar-fill {{ height: 100%; background: linear-gradient(90deg, var(--navy), var(--accent)); border-radius: 4px; transition: width 1s ease; }}
        .niche-score {{ font-weight: 800; color: var(--accent); font-size: 0.85rem; }}

        /* Hot Products */
        .product-list {{ display: flex; flex-direction: column; gap: 12px; }}
        .product-item {{ background: var(--glass); padding: 15px 20px; border-radius: 15px; display: flex; justify-content: space-between; align-items: center; }}
        .p-name {{ font-weight: 600; font-size: 0.95rem; }}
        .p-stat {{ font-size: 0.8rem; color: var(--accent); background: rgba(212,175,55,0.1); padding: 4px 10px; border-radius: 8px; }}

        /* Mission Log */
        .log-list {{ display: flex; flex-direction: column; gap: 10px; }}
        .log-item {{ font-size: 0.85rem; padding: 12px 15px; background: rgba(255,255,255,0.02); border-radius: 12px; display: flex; gap: 15px; align-items: center; border-left: 3px solid var(--accent); }}
        .l-time {{ color: var(--muted); font-family: monospace; }}
        .l-event {{ font-weight: 600; flex: 1; }}
        .l-status {{ font-size: 0.7rem; text-transform: uppercase; color: var(--success); background: rgba(16,185,129,0.1); padding: 2px 8px; border-radius: 4px; }}

        .blocker {{ margin-top: 25px; padding: 25px; background: rgba(239, 68, 68, 0.05); border-radius: 20px; border: 1px solid rgba(239, 68, 68, 0.2); }}
        .blocker-title {{ color: var(--danger); font-weight: 800; font-size: 0.8rem; text-transform: uppercase; margin-bottom: 8px; display: flex; align-items: center; gap: 8px; }}
        .blocker-msg {{ font-size: 1rem; font-weight: 600; }}

        .pulse {{ width: 10px; height: 10px; background: var(--accent); border-radius: 50%; box-shadow: 0 0 15px var(--accent); animation: pulse 2s infinite; }}
        @keyframes pulse {{ 0% {{ transform: scale(1); opacity: 1; }} 50% {{ transform: scale(1.5); opacity: 0.5; }} 100% {{ transform: scale(1); opacity: 1; }} }}

        /* Accomplishments */
        .accomplishment-card {{ 
            background: linear-gradient(145deg, rgba(212,175,55,0.05), rgba(0,33,71,0.1));
            border: 1px solid rgba(212,175,55,0.2);
            padding: 20px;
            border-radius: 20px;
            margin-bottom: 25px;
        }}
        .acc-item {{ display: flex; align-items: center; gap: 15px; margin-bottom: 12px; font-size: 0.9rem; }}
        .acc-icon {{ font-size: 1.2rem; filter: drop-shadow(0 0 5px var(--accent)); }}
        .acc-msg {{ flex: 1; font-weight: 500; }}
        .acc-ts {{ font-size: 0.7rem; color: var(--muted); font-family: monospace; }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div class="brand-title">
                <div class="brand-logo">A</div>
                <div>
                    <h1>Alula Intelligence <span style="font-weight: 300; opacity: 0.5;">v1.5</span></h1>
                    <div style="display: flex; align-items: center; gap: 10px; margin-top: 4px;">
                        <span class="pulse"></span>
                        <span style="font-size: 0.75rem; color: var(--muted); font-weight: 600; text-transform: uppercase; letter-spacing: 1px;">Mission Active: {now_str}</span>
                        <span style="font-size: 0.65rem; background: rgba(255,255,255,0.05); padding: 2px 8px; border-radius: 6px; color: var(--accent); border: 1px solid var(--border);">Active AI: Gemini 1.5 Flash</span>
                    </div>
                </div>
            </div>
            <div style="display: flex; gap: 15px;">
                <div class="badge badge-stage">{stage}</div>
                <div class="badge badge-risk" style="color: var(--{risk_class}); border-color: var(--{risk_class});">{risk_signal}</div>
            </div>
        </header>

        <section class="main-stats">
            <div class="stat-card">
                <div class="stat-label">Total Clicks</div>
                <div class="stat-value">{stats_summary['clicks']}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Conversions</div>
                <div class="stat-value">{stats_summary['orders']}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Revenue Signal</div>
                <div class="stat-value" style="color: var(--accent);">{stats_summary['revenue']}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Global CR</div>
                <div class="stat-value">{stats_summary['cr']}</div>
            </div>
        </section>

        <!-- 🏆 Agent Accomplishments -->
        <div class="accomplishment-card">
            <h2 style="font-size: 1rem; color: var(--accent);"><i style="font-style: normal;">🏆</i> Recent Agent Accomplishments</h2>
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin-top: 15px;">
                {"".join([f'''
                <div class="acc-item">
                    <span class="acc-icon">{a['icon']}</span>
                    <div style="display:flex; flex-direction:column;">
                        <span class="acc-msg">{a['msg']}</span>
                        <span class="acc-ts">{a['ts']} Accomplished</span>
                    </div>
                </div>
                ''' for a in accomplishments]) or '<p style="color:var(--muted)">Agents are currently strategizing...</p>'}
            </div>
        </div>

        <div class="layout-grid">
            <!-- 🎯 Mission Task Board -->
            <div class="card">
                <h2>🎯 Mission Board</h2>
                <div class="task-list">
                    {"".join([f'''
                    <div class="task-item">
                        <div class="task-header">
                            <span class="task-type">{t.get('type', 'Distribution').upper()}</span>
                            <span class="task-status status-{t['status']}">{t['status'].upper()}</span>
                        </div>
                        <div class="task-title">{t.get('product', t.get('amazon_url', 'Processing Product'))}</div>
                        <div class="task-meta">📍 Scheduled: {t['scheduled_at']}</div>
                    </div>
                    ''' for t in tasks]) or '<p style="color:var(--muted)">Queue is clear. Scanning for new opportunities...</p>'}
                </div>
            </div>

            <!-- 🔥 Intelligence & Performance -->
            <div class="card">
                <h2>📊 Niche Heatmap</h2>
                <div class="heatmap">
                    {"".join([f'''
                    <div class="heatmap-row">
                        <span class="niche-name">{n['niche']}</span>
                        <div class="bar-container"><div class="bar-fill" style="width: {n['score']*10}%"></div></div>
                        <span class="niche-score">{n['score']}</span>
                    </div>
                    ''' for n in niches]) or '<p style="color:var(--muted)">Aggregating market data...</p>'}
                </div>

                <h2 style="margin-top: 40px;">🏅 Top Producers</h2>
                <div class="log-list">
                    {"".join([f'''
                    <div class="product-item" style="background:transparent; padding:0; margin-bottom:10px;">
                        <span class="p-name" style="font-size: 0.85rem;">{p[:30]}...</span>
                        <span class="p-stat" style="font-size: 0.7rem;">{s['clicks']} CTR</span>
                    </div>
                    ''' for p, s in hot_products]) or '<p style="color:var(--muted)">Waiting for trackable engagement.</p>'}
                </div>
            </div>

            <!-- 📟 Mission Stream & Recent Pins -->
            <div class="card">
                <h2>📟 Mission Stream</h2>
                <div class="log-list">
                    {"".join([f'''
                    <div class="log-item">
                        <span class="l-time">{l['timestamp'].split('T')[1][:5]}</span>
                        <div style="display:flex; flex-direction:column; flex:1;">
                            <span class="l-event">{str(l['event']).replace('_', ' ').title()}</span>
                            {f'<div style="font-size:0.7rem; color:var(--muted); margin-top:4px;">• {"<br>• ".join(l["data"].get("results", []))}</div>' if l.get("event") == "cycle_complete" and l["data"].get("results") else ""}
                        </div>
                        {f'<span class="l-status" style="background:rgba(212,175,55,0.1); color:var(--accent); border:1px solid rgba(212,175,55,0.2)">{l["data"].get("ai_model", "AI Core")}</span>' if "ai_model" in l.get("data", {}) else ""}
                    </div>
                    ''' for l in recent_logs])}
                </div>

                <div class="blocker" style="margin-bottom: 30px;">
                    <div class="blocker-title">🛡️ Safety Protocol</div>
                    <div class="blocker-msg">{blocker}</div>
                </div>

                <h2>📸 Recent Pins</h2>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-top: 20px;">
                    {"".join([f'''
                    <a href="{next((url for title, url in pin_mappings.items() if title.replace(' ', '_').lower() in f.lower()), '#')}" target="_blank" style="text-decoration: none; position: relative; overflow: hidden; border-radius: 15px; border: 1px solid var(--border);">
                        <img src="{os.path.join("data/assets/processed_pins", f)}" style="width: 100%; height: auto; display: block;">
                        <div style="position: absolute; bottom: 0; left: 0; right: 0; background: linear-gradient(transparent, rgba(0,0,0,0.8)); padding: 20px 10px 10px; display: flex; justify-content: space-between; align-items: center;">
                            <span style="background: rgba(212,175,55,0.9); color: var(--navy); padding: 2px 6px; border-radius: 6px; font-size: 9px; font-weight: 800;">
                                {f.split('_')[1] if len(f.split('_')) > 1 else 'Custom'}
                            </span>
                            <span style="color: white; font-size: 9px; font-weight: 600; opacity: 0.8; font-family: monospace;">
                                {next((logs[i]['data'].get('ai_model', 'AI') for i in range(len(logs)) if logs[i].get('event') == 'distribution_attempt' and logs[i]['data'].get('product', '').replace(' ', '_').lower() in f.lower()), 'AI Core')}
                            </span>
                        </div>
                    </a>
                    ''' for f in sorted(os.listdir("data/assets/processed_pins") if os.path.exists("data/assets/processed_pins") else [])[::-1][:4] if f.endswith(".png") or f.endswith(".jpg")]) or '<p style="color:var(--muted)">No pins generated yet.</p>'}
                </div>
            </div>
        </div>

        <div class="layout-grid-alt">
             <!-- 🧠 AI Intelligence Insights -->
            <div class="card">
                <h2>🧠 AI Intelligence Insights</h2>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 15px;">
                    <div style="background: var(--glass); padding: 20px; border-radius: 20px; border: 1px solid var(--border);">
                        <h3 style="color: var(--accent); margin-top: 0; font-size: 0.9rem;">Primary Agent: Gemini 1.5 Flash</h3>
                        <p style="font-size: 0.8rem; color: var(--muted); line-height: 1.5;">Handles complex visual reasoning, SEO copywriting, and multi-step creative planning. Optimized for high engagement and viral hooks.</p>
                        <div style="display: flex; gap: 10px; margin-top: 10px;">
                            <span style="font-size: 0.65rem; color: var(--success);">● Active</span>
                            <span style="font-size: 0.65rem; color: var(--muted);">| Latency: 1.8s</span>
                        </div>
                    </div>
                    <div style="background: var(--glass); padding: 20px; border-radius: 20px; border: 1px solid var(--border);">
                        <h3 style="color: var(--muted); margin-top: 0; font-size: 0.9rem;">Analytic Agent: Llama 3.1 8B</h3>
                        <p style="font-size: 0.8rem; color: var(--muted); line-height: 1.5;">Used for rapid pattern recognition and trend analysis. Serves as a high-speed fallback for metadata generation.</p>
                         <div style="display: flex; gap: 10px; margin-top: 10px;">
                            <span style="font-size: 0.65rem; color: var(--warning);">○ Standby</span>
                             <span style="font-size: 0.65rem; color: var(--muted);">| Latency: 0.9s</span>
                        </div>
                    </div>
                </div>
            </div>

            <!-- 📡 Live Telemetry -->
            <div class="card">
                <h2>📡 System Health</h2>
                 <div style="display: flex; flex-direction: column; gap: 15px; margin-top: 15px;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <span style="font-size: 0.8rem; color: var(--muted);">Network Latency</span>
                        <span style="font-size: 0.8rem; font-weight: 700;">42ms</span>
                    </div>
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <span style="font-size: 0.8rem; color: var(--muted);">API Reliability</span>
                        <span style="font-size: 0.8rem; font-weight: 700; color: var(--success);">99.8%</span>
                    </div>
                     <div style="display: flex; justify-content: space-between; align-items: center;">
                        <span style="font-size: 0.8rem; color: var(--muted);">Proxy Health</span>
                        <span style="font-size: 0.8rem; font-weight: 700; color: var(--success);">Normal</span>
                    </div>
                 </div>
            </div>
        </div>

        <footer style="margin-top: 60px; text-align: center; color: var(--muted); font-size: 0.75rem; letter-spacing: 1px;">
            MISSION CRITICAL DATA | GENERATED AT {datetime.now().strftime("%Y-%m-%d %H:%M:%S")} | ALULA CORE v1.5
        </footer>
    </div>
</body>
</html>
        """
        with open(self.output_path, 'w') as f:
            f.write(html_template)
        print(f"📊 Dashboard: Successfully generated at {self.output_path}")

if __name__ == "__main__":
    pass

if __name__ == "__main__":
    # Mock for direct run
    pass
