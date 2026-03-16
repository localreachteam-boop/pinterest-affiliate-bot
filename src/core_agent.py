import json
import os
import time
from src.skills.opportunity_radar import OpportunityRadar
from src.skills.niche_scoring import NicheScoring
from src.skills.product_discovery import ProductDiscovery
from src.skills.pattern_intelligence import PatternIntelligence
from src.skills.growth_engine import GrowthEngine
from src.skills.self_healing import SelfHealing
from src.scheduler import Scheduler

class MaziwaEngine:
    """
    The Autonomous Core Agent (Maziwa Engine) 🚀
    Orchestrates all skills to run the affiliate business without manual control.
    """
    def __init__(self):
        print("🚀 Initializing Maziwa Engine...")
        self.radar = OpportunityRadar()
        self.scorer = NicheScoring()
        self.discovery = ProductDiscovery()
        self.intelligence = PatternIntelligence()
        self.scheduler = Scheduler()
        self.growth = GrowthEngine(self.scheduler)
        self.healing = SelfHealing(self.discovery.amazon_engine)
        
        self.state_file = "data/engine_state.json"
        self.load_state()

    def load_state(self):
        if os.path.exists(self.state_file):
            with open(self.state_file, 'r') as f:
                self.state = json.load(f)
        else:
            self.state = {"proven_niches": ["Home Gadgets"], "tested_niches": [], "total_revenue": 0.0}

    def save_state(self):
        with open(self.state_file, 'w') as f:
            json.dump(self.state, f, indent=2)

    def run_autonomous_cycle(self):
        """
        Runs one full cycle of the agent's logic.
        """
        print("\n--- Starting Autonomous Cycle ---")
        
        # 1. Exploration Rule (80/20)
        import random
        mode = "PROVEN" if random.random() < 0.8 else "EXPLORE"
        print(f"🧭 Mode: {mode}")

        # 2. Opportunity Radar & Niche Scoring
        trends = self.radar.scan_all()
        approved_niches = self.scorer.process_trends(trends)

        if not approved_niches:
            print("⚠️ No high-scoring niches found. Retrying in next cycle.")
            return

        # 3. Product Discovery
        discovered_products = self.discovery.process_niches(approved_niches)
        
        for product in discovered_products:
            # 4. Content Creation & Pattern Detection
            hook = self.intelligence.get_best_hook(platform="Pinterest")
            print(f"🎬 Content Bot: Using hook '{hook}' for product '{product['name']}'")
            
            # 5. Scheduling
            self.scheduler.add_to_queue(
                tiktok_url="https://www.tiktok.com/simulated_find", 
                amazon_url=product["affiliate_link"]
            )
            print(f"📅 Scheduler: Task queued for {product['name']}")

        # 6. Bottleneck Detection & Self-Healing
        self.detect_bottlenecks()
        
        print("--- Cycle Complete ---\n")

    def detect_bottlenecks(self):
        """Skill 8 addon: Blocker Detection."""
        print("🔍 Blocker Detection: Analyzing system health...")
        # Check for broken links in the queue
        # For demo, we just simulate health check
        status = self.healing.check_link_health("https://www.amazon.com")
        if status != "healthy":
            self.healing.repair_bottleneck("broken_link", {"product": "Trending Gadget"})

if __name__ == "__main__":
    engine = MaziwaEngine()
    # Run one cycle for demonstration
    engine.run_autonomous_cycle()
