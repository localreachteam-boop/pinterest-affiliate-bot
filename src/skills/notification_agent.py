import requests
import os
import json
from datetime import datetime

class NotificationAgent:
    """
    Skill: NOTIFICATION_AGENT 📢
    Manages outbound alerts to Discord, Telegram, or other webhooks.
    """
    def __init__(self):
        self.webhook_url = os.getenv("DISCORD_WEBHOOK_URL")
        self.important_only = os.getenv("NOTIFICATION_IMPORTANT_ONLY", "True").lower() == "true"

    def notify(self, title, message, level="info"):
        """Sends a notification to the configured Discord webhook."""
        if not self.webhook_url:
            print(f"⚠️ Notification skipped (No Webhook): {title} - {message}")
            return

        # Spam Filter: Only notify on important events if enabled
        important_levels = ["warning", "error", "critical", "success"]
        if self.important_only and level not in important_levels:
            # We skip "info" messages unless they are critical milestones (handled by success level)
            print(f"🧊 Notification Filtered (Spam Prevention): {title}")
            return

        colors = {
            "info": 3447003,    # Blue
            "success": 3066993, # Green
            "warning": 16776960,# Yellow
            "error": 15158332,   # Red
            "critical": 10038562 # Dark Red
        }

        color = colors.get(level, colors["info"])
        
        payload = {
            "embeds": [{
                "title": f"{self.get_emoji(level)} {title}",
                "description": message,
                "color": color,
                "timestamp": datetime.now().isoformat(),
                "fields": [
                    {
                        "name": "⌨️ Mission Controls (Copy-Paste)",
                        "value": "```bash\n# Refresh Dashboard\npython3 refresh_dashboard.py\n\n# Emergency Stop\npkill -f agent_manager.py\n```",
                        "inline": False
                    }
                ],
                "footer": {
                    "text": "Maziwa Engine | Autonomous Affiliate Bot"
                }
            }]
        }

        try:
            response = requests.post(self.webhook_url, json=payload, timeout=10)
            if response.status_code == 204:
                print(f"📢 Discord Notification Sent: {title}")
                return True
            else:
                print(f"❌ Failed to send Discord notification: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Notification Error: {e}")
            return False

    def get_emoji(self, level):
        emojis = {
            "info": "ℹ️",
            "success": "✅",
            "warning": "⚠️",
            "error": "❌",
            "critical": "🚨"
        }
        return emojis.get(level, "🛡️")

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    # Test notification
    notifier = NotificationAgent()
    notifier.notify("System Bootstrap", "NotificationAgent is online and connected.", "success")
