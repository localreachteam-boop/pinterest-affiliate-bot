import json
import os
import time
from datetime import datetime, timedelta

class HumanizerGuard:
    """
    Skill: HUMANIZER_GUARD 🛡️
    Platform safety and behavior control module.
    Classifies risk levels and enforces cooldowns and fallback routing.
    """
    def __init__(self, memory_path="memory/knowledge_base/risk_log.json"):
        self.memory_path = memory_path
        os.makedirs(os.path.dirname(self.memory_path), exist_ok=True)
        self.cooldowns = {} # platform -> end_time
        self.risk_levels = {} # platform -> level (0-3)
        from src.skills.notification_agent import NotificationAgent
        self.notifier = NotificationAgent()
        self.load_state()

    def load_state(self):
        if os.path.exists(self.memory_path):
            try:
                with open(self.memory_path, 'r') as f:
                    data = json.load(f)
                    # We only care about active cooldowns and recent levels
                    for platform, state in data.get("active_risk", {}).items():
                        self.risk_levels[platform] = state.get("level", 0)
                        expiry = state.get("cooldown_expiry")
                        if expiry:
                            self.cooldowns[platform] = datetime.fromisoformat(expiry)
            except:
                pass

    def save_state(self, report):
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            **report
        }
        
        # Maintain a history file
        history_path = "memory/knowledge_base/risk_history.json"
        history = []
        if os.path.exists(history_path):
            with open(history_path, 'r') as f:
                history = json.load(f)[-100:] # Keep last 100
        history.append(log_entry)
        with open(history_path, 'w') as f:
            json.dump(history, f, indent=2)

        # Update active risk state
        state = {
            "active_risk": {
                report["Platform"]: {
                    "level": report["Risk Level"],
                    "cooldown_expiry": self.cooldowns.get(report["Platform"], datetime.now()).isoformat(),
                    "last_signal": report["Risk Signal Detected"]
                }
            }
        }
        with open(self.memory_path, 'w') as f:
            json.dump(state, f, indent=2)

    def check_health(self, platform):
        """Recheck current platform health before any action."""
        now = datetime.now()
        
        # 1. Check Cooldown
        if platform in self.cooldowns and now < self.cooldowns[platform]:
            remaining = (self.cooldowns[platform] - now).total_seconds()
            return False, f"COOLDOWN ACTIVE: {int(remaining)}s remaining."
        
        # 2. Check Risk Level
        level = self.risk_levels.get(platform, 0)
        if level >= 2:
            return False, f"RISK LEVEL {level}: Platform actions restricted."
            
        return True, "NORMAL"

    def report_risk(self, platform, action, signal):
        """Classifies risk and determines response."""
        level = 0
        response = "Proceed cautiously"
        cooldown_min = 0
        human_needed = False
        fallback = "Continue current track"

        # LEVEL 1: CAUTION
        if any(s in signal.lower() for s in ["slow loading", "friction", "one failed"]):
            level = 1
            response = "Increase delays, reduce retries"
            cooldown_min = 5
            fallback = "Prepare offline assets"

        # LEVEL 2: WARNING
        elif any(s in signal.lower() for s in ["captcha", "suspicious", "verify", "rate limited", "try again later", "temporary restriction"]):
            level = 2
            response = "STOP platform actions, begin cooldown"
            cooldown_min = 60
            human_needed = True
            fallback = "Trend & Product Research (Offline)"

        # LEVEL 3: BLOCK
        elif any(s in signal.lower() for s in ["blocked", "automation detected", "locked", "forbidden", "community guideline", "policy warning"]):
            level = 3
            response = "ABORT automation, reroute system"
            cooldown_min = 1440 # 24 hours
            human_needed = True
            fallback = "Strategy Review & Niche Discovery"

        # Apply Cooldown
        if cooldown_min > 0:
            self.cooldowns[platform] = datetime.now() + timedelta(minutes=cooldown_min)
        
        self.risk_levels[platform] = level
        
        report = {
            "Platform": platform,
            "Current Action": action,
            "Risk Signal Detected": signal,
            "Risk Level": level,
            "Why It Matters": "Protects account health and prevents permanent bans.",
            "Immediate Response": response,
            "Cooldown Decision": f"{cooldown_min} minutes",
            "Whether Human Review Is Needed": "YES" if human_needed else "NO",
            "Safe Fallback Task": fallback,
            "Memory To Store": f"Detected {signal} during {action}. Applied level {level} risk."
        }
        
        self.save_state(report)
        
        # Notify via Discord Webhook
        level_map = {0: "info", 1: "warning", 2: "error", 3: "critical"}
        self.notifier.notify(
            f"Risk Detected: {platform}", 
            f"Signal: **{signal}**\nLevel: **{level}**\nImmediate Response: {response}",
            level_map.get(level, "warning")
        )
        
        return report

    def print_report(self, r):
        print("\n" + "="*50)
        print("HUMANIZER REPORT")
        for k, v in r.items():
            print(f"{k}: {v}")
        print("="*50 + "\n")

if __name__ == "__main__":
    guard = HumanizerGuard()
    r = guard.report_risk("Pinterest", "Login", "Automation Detected Warning")
    guard.print_report(r)
