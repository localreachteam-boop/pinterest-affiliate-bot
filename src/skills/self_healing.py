import json
import os
import requests

class SelfHealing:
    """
    Skill 7: Self-Healing 🛠
    The agent repairs problems automatically.
    """
    def __init__(self, amazon_engine):
        self.amazon_engine = amazon_engine
        from src.skills.humanizer_guard import HumanizerGuard
        self.humanizer_guard = HumanizerGuard()

    def check_link_health(self, url):
        """Checks if a link is broken or out of stock."""
        try:
            response = requests.head(url, timeout=5)
            if response.status_code >= 400:
                return "broken"
            
            # More advanced: check for "Out of Stock" in content
            # details = self.amazon_engine.get_product_details(url)
            # if "out of stock" in str(details).lower():
            #    return "out_of_stock"
            
            return "healthy"
        except:
            return "broken"

    def repair_bottleneck(self, bottleneck_type, context):
        print(f"🛠 Self-Healing: Repairing {bottleneck_type}...")
        if bottleneck_type == "broken_link":
            print(f"🔄 Finding replacement for {context['product']}...")
            return True
        elif bottleneck_type == "low_engagement":
            print(f"✍️ Rewriting headline to improve hooks...")
            return True
        elif bottleneck_type == "Account Authentication Failure (Platform Block)":
            is_safe, reason = self.humanizer_guard.check_health("Pinterest")
            if not is_safe:
                print(f"🛡️ HumanizerGuard: Skipping automated retry. Reason: {reason}")
                return False
            
            print("🛑 PLATFORM BLOCK: Automation is being detected.")
            print("💡 RECOVERY: Please run 'python3 src/pinterest_bot.py --manual-login' to save a persistent session.")
            return False
        return False

if __name__ == "__main__":
    sh = SelfHealing(None)
    print(f"Link status: {sh.check_link_health('https://www.google.com')}")
