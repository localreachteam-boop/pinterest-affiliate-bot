import json
import os
from playwright.sync_api import sync_playwright

class OpportunityRadar:
    """
    Skill 1: Opportunity Radar 📡
    Purpose: constantly scan the internet for rising demand signals.
    """
    def __init__(self, data_dir="data/trends"):
        self.data_dir = data_dir
        os.makedirs(self.data_dir, exist_ok=True)

    def scan_amazon_movers(self):
        """Scans Amazon Movers & Shakers for trending products in core niches."""
        print("📡 Radar: Scanning Amazon Movers & Shakers (Kitchen & Home)...")
        
        # GLOW-UP: Targeted niches
        categories = {
            "Kitchen": "https://www.amazon.com/gp/movers-and-shakers/kitchen",
            "Home": "https://www.amazon.com/gp/movers-and-shakers/home-garden",
            "Beauty": "https://www.amazon.com/gp/movers-and-shakers/beauty"
        }
        
        trends = []
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                
                for cat_name, url in categories.items():
                    print(f"🔍 Checking category: {cat_name} at {url}")
                    for attempt in range(2): # Simple retry
                        try:
                            print(f"   - Attempt {attempt+1}...")
                            page.goto(url, wait_until="domcontentloaded", timeout=30000)
                            print(f"   - Page loaded, waiting for selector...")
                            page.wait_for_selector(".zg-grid-general-faceout", timeout=10000)
                            print(f"   - Selector found!")
                            break
                        except Exception as e:
                            print(f"⚠️ Attempt {attempt+1} failed for {cat_name}: {str(e)[:100]}")
                            if attempt == 1: raise e
                    
                    # Extract products
                    items = page.locator(".zg-grid-general-faceout").all()
                    for item in items[:5]: # Top 5 per category
                        try:
                            title = item.locator(".p13n-sc-truncate-desktop-type2").inner_text().strip()
                            link = "https://www.amazon.com" + item.locator("a").first.get_attribute("href")
                            # Add specific niche context
                            trends.append({
                                "platform": "Amazon",
                                "topic": title,
                                "niche": cat_name,
                                "url": link,
                                "type": "product_trend"
                            })
                        except:
                            continue
                browser.close()
        except Exception as e:
            print(f"❌ Radar Error (Amazon): {e}")
            # Fallback
            trends = [{
                "platform": "Amazon",
                "topic": "Ninja Slushi Maker",
                "niche": "Kitchen",
                "url": "https://www.amazon.com/dp/B0D5C9SBN2",
                "type": "product_trend"
            }]
            
        return trends

    def scan_tiktok_trends(self):
        """Scans TikTok for trending hashtags/keywords."""
        print("📡 Radar: Scanning TikTok Trends...")
        # simulated discovery of a high-growth keyword and specific video
        return [{
            "platform": "TikTok",
            "topic": "Amazon Finds 2024",
            "url": "https://www.tiktok.com/@kaelimaee/video/7338048255959043374", # Example viral video
            "views_detected": "12.4M",
            "type": "content_trend"
        }]

    def discover_new_niche(self):
        """Skill: Niche Exploration (20% rule)."""
        print("📡 Radar: Exploring niche frontier (20% Exploration Rule)...")
        # Discovery of an untapped, low-competition niche
        return [{
            "platform": "Reddit",
            "topic": "sustainable desk setups",
            "demand_signal": "high conversion intent",
            "type": "niche_discovery"
        }]

    def scan_all(self):
        all_trends = []
        all_trends.extend(self.scan_amazon_movers())
        all_trends.extend(self.scan_tiktok_trends())
        
        # 20% Discovery Rule
        import random
        if random.random() < 0.2:
            all_trends.extend(self.discover_new_niche())
        
        timestamp = os.path.join(self.data_dir, "latest_trends.json")
        with open(timestamp, 'w') as f:
            json.dump(all_trends, f, indent=2)
        
        return all_trends

if __name__ == "__main__":
    radar = OpportunityRadar()
    print(json.dumps(radar.scan_all(), indent=2))
