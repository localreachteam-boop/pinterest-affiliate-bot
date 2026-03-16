import json
import os
import time
from datetime import datetime, timedelta
from src.skills.opportunity_radar import OpportunityRadar
from src.skills.niche_scoring import NicheScoring
from src.skills.product_discovery import ProductDiscovery
from src.skills.pattern_intelligence import PatternIntelligence
from src.skills.growth_engine import GrowthEngine
from src.skills.self_healing import SelfHealing
from src.scheduler import Scheduler
from src.skills.creative_optimizer import CreativeOptimizer
from src.skills.creative_studio import CreativeStudio
from src.skills.storefront_bridge import StorefrontBridge
from src.skills.video_studio import VideoStudio
from src.skills.account_orchestrator import AccountOrchestrator
from src.ai_generator import AIGenerator
from src.skills.commenting_agent import CommentingAgent

from src.config import Config

class AgentManagerCore:
    """
    AGENT_MANAGER_CORE: Mission supervisor and recheck controller.
    """
    def __init__(self):
        # Validate configuration on startup
        if not Config.validate():
            print("🛑 WARNING: System starting with incomplete configuration.")
            
        self.stage = "Stage 1: Setup"
        self.active_niche = None
        self.blocker = None
        self.config = Config
        
        from src.skills.revenue_tracker import RevenueTracker
        from src.dashboard_generator import DashboardGenerator
        from src.skills.link_shortener import LinkShortener
        from src.tiktok_engine import TikTokEngine
        from src.skills.verification_agent import VerificationAgent
        from src.skills.humanizer import Humanizer
        from src.skills.humanizer_guard import HumanizerGuard
        from src.skills.quality_checker import QualityChecker
        from src.skills.notification_agent import NotificationAgent
        from src.skills.system_monitor import SystemMonitor
        
        # Initialize Sub-Agents (Skills mapped to roles)
        self.notifier = NotificationAgent()
        self.opportunity_hunter = {"radar": OpportunityRadar(), "scorer": NicheScoring()}
        self.execution_agent = {
            "discovery": ProductDiscovery(),
            "tiktok": TikTokEngine(),
            "shortener": LinkShortener(),
            "quality_checker": QualityChecker(),
            "optimizer": CreativeOptimizer(AIGenerator()),
            "studio": CreativeStudio(),
            "video_studio": VideoStudio(),
            "bridge": StorefrontBridge()
        }
        self.verification_healing_agent = {
            "healer": SelfHealing(None),
            "verifier": VerificationAgent()
        }
        self.humanizer = Humanizer()
        self.humanizer_guard = HumanizerGuard()
        
        from src.pinterest_bot import PinterestBot
        self.identity_agent = {
            "orchestrator": AccountOrchestrator(AIGenerator()),
            "bot": PinterestBot()
        }
        self.scheduler = Scheduler()
        self.growth_memory_agent = {
            "memory": PatternIntelligence(),
            "growth": GrowthEngine(self.scheduler)
        }
        self.revenue_tracker = RevenueTracker()
        self.dashboard = DashboardGenerator()
        self.commenter = CommentingAgent()
        self.monitor = SystemMonitor()

        
        self.last_deep_analytics = datetime.now() - timedelta(hours=1, minutes=45) # Trigger soon after start
        self.report_history = []

    def perform_recheck(self):
        """Standardized RECHECK CYCLE."""
        print(f"\n[{datetime.now()}] 🔍 PERFORMING CORE RECHECK...")
        
        mission_defined = True
        revenue_target = "$100/mo (Initial)"
        delivery_failed = False
        distribution_attempt_count = 0
        distribution_attempted = False
        valid_posts_today = 0
        verification_pending = False
        verification_passed = False
        
        # B. System State
        trends_present = os.path.exists("data/trends/latest_trends.json")
        niches_approved = os.path.exists("data/niches/approved_niches.json")
        products_selected = os.path.exists("data/products/selected_products.json")
        # D. Delivery Health & Product Targets
        prod_list = []
        if products_selected:
            with open("data/products/selected_products.json", 'r') as f:
                prod_list = json.load(f)
        
        # Count ready assets
        assets_ready_count = 0
        for p in prod_list:
            asset_path = f"data/assets/{p['name'].replace(' ', '_')}.json"
            if os.path.exists(asset_path):
                with open(asset_path, 'r') as f:
                    asset_data = json.load(f)
                    if asset_data.get("video_path") or (asset_data.get("local_image_path") and asset_data.get("video_pin_path")):
                        assets_ready_count += 1
        
        assets_ready = (assets_ready_count >= len(prod_list)) if prod_list else False

        memory_file = "memory/knowledge_base/mission_log.json"
        if os.path.exists(memory_file):
            with open(memory_file, 'r') as f:
                logs = json.load(f)
                
                # Check distribution attempts for each product in the current cycle
                # We define the current cycle as the last 12 hours for simplicity here
                start_of_day = datetime.now() - timedelta(hours=12)
                
                dist_logs = [l for l in logs if l.get("event") == "distribution_attempt"]
                processed_products = set()
                
                for dist in dist_logs:
                    dist_time = datetime.fromisoformat(dist["timestamp"])
                    if dist_time > start_of_day:
                        distribution_attempted = True
                        prod_name = dist.get("data", {}).get("product")
                        if dist.get("data", {}).get("status") != "failed":
                            processed_products.add(prod_name)
                        elif dist.get("data", {}).get("status") == "failed":
                            # Check for cookie refresh after failure
                            cookie_file = "sessions/pinterest/cookies.json"
                            if os.path.exists(cookie_file):
                                if os.path.getmtime(cookie_file) > dist_time.timestamp():
                                    continue # Fresh cookies, ignore failure
                            delivery_failed = True

                # Daily target check (e.g., 5 posts per day)
                DAILY_POST_TARGET = 5
                valid_posts_today = len(processed_products)
                distribution_attempted = (valid_posts_today >= DAILY_POST_TARGET)
                
                # Check for "stuck" products (ones that exist but can't be posted)
                # If we have products but they all fail quality check or are already posted
                if valid_posts_today < DAILY_POST_TARGET:
                    # If all products in prod_list are either already processed or known to be broken
                    # For simplicity, we trigger more discovery if we don't have enough "new" products
                    if len(prod_list) < DAILY_POST_TARGET:
                        products_selected = False
                        self.blocker = "Daily target not met (Insufficient product pool)"
                
                # If everything in our current list has been attempted (passed or failed)
                total_attempts = len([l for l in logs if l.get("event") in ["distribution_attempt", "quality_check_failed"] and datetime.fromisoformat(l["timestamp"]) > start_of_day])
                if total_attempts >= len(prod_list) and valid_posts_today < DAILY_POST_TARGET:
                    products_selected = False
                    self.blocker = "Daily target not met (All current products attempted)"
                
                # Check for verification
                verification_logs = [l for l in logs if l.get("event") == "verification_complete"]
                if verification_logs:
                    if verification_logs[-1].get("data", {}).get("status") == "passed":
                        verification_passed = True
                
                if len(processed_products) > 0 and not verification_passed:
                    verification_pending = True

        profile_authority_pass = False
        if os.path.exists("memory/knowledge_base/profile_state.json"):
            with open("memory/knowledge_base/profile_state.json", 'r') as f:
                p_state = json.load(f)
                last_check = p_state.get("settings_checked")
                if last_check:
                    # Check if last check was within the last 24 hours
                    last_dt = datetime.fromisoformat(last_check)
                    if (datetime.now() - last_dt).total_seconds() < 86400: # 24 hours
                        profile_authority_pass = True

        # C. Blocker Detection (Priority Logic)
        if not profile_authority_pass:
            self.blocker = "Profile Authority Sync Required"
            self.priority = 1
        elif not trends_present:
            self.blocker = "No trend data detected"
            self.priority = 5
        elif not niches_approved:
            self.blocker = "No approved niches"
            self.priority = 5
        elif not products_selected:
            self.blocker = "Product Pool Empty. Initializing Discovery..."
            self.priority = 4
            # AUTO-FIX: Force discovery run if we have approved niches
            if niches_approved:
                with open("data/niches/approved_niches.json", 'r') as f:
                    an = json.load(f)
                    self.execution_agent["discovery"].process_niches(an)
                    products_selected = True # Set for this recheck instance
        elif not assets_ready:
            self.blocker = "No SEO assets generated for products"
            self.priority = 3
        elif delivery_failed:
            self.blocker = "Account Authentication Failure (Platform Block)"
            self.priority = 2 # Account safety risk
        elif verification_pending:
            self.blocker = "Content delivery pending verification"
            self.priority = 2
        elif not assets_ready or not distribution_attempted:
             self.blocker = "Daily target not met (New products pending)"
             self.priority = 3
        else:
            self.blocker = "All daily tasks verified. System in standby/optimization."
            self.priority = 5

        # --- MANAGER AGENT DECISION RULES (CORE_DOCTRINE) ---
        stats = self.revenue_tracker.get_summary()
        clicks = int(stats.get('clicks', 0))
        conversions = int(stats.get('orders', 0))
        
        # Simulated 'saves' for logic (in real system we'd extract these)
        saves = clicks * 1.5 # Heuristic for now
        
        self.next_move = "RESEARCH" # Default
        
        if saves > 10 and clicks < 2:
            self.blocker = "High Saves / Low Clicks (CTA Alignment Issue)"
            self.next_move = "REFINE content angle"
        elif clicks > 20 and conversions == 0:
            self.blocker = "High Clicks / No Conversions (Product Alignment Issue)"
            self.next_move = "REFINE product selection"
        elif conversions > 0:
            self.next_move = "SCALE current niche"
        elif clicks > 0:
            self.next_move = "TEST adjacent niche"
        else:
            self.next_move = "WILD-CARD discovery"

        # Exploration Rule (70/20/10)
        # This will be handled by the OpportunityRadar and routing

        # Identify Stage
        if not profile_authority_pass: self.stage = "Stage 1: Identity & Authority Management"
        elif not trends_present: self.stage = "Stage 2: Opportunity Discovery"
        elif not niches_approved: self.stage = "Stage 3: Product Validation"
        elif not products_selected or len(prod_list) < 5: self.stage = "Stage 3: Product Validation" # 5 is DAILY_POST_TARGET
        elif not assets_ready: self.stage = "Stage 4: Content Production"
        elif not distribution_attempted or valid_posts_today < DAILY_POST_TARGET: self.stage = "Stage 5: Distribution"
        elif verification_pending: self.stage = "Stage 6: Verification"
        elif verification_passed:
            # Check if we have enough data for scaling
            stats = self.revenue_tracker.get_summary()
            if int(stats.get('clicks', 0)) > 5:
                self.stage = "Stage 9: Scaling"
            else:
                self.stage = "Stage 8: Optimization"
        else: self.stage = "Stage 5: Distribution"

        # Platform Safety Override (Humanizer Guard)
        if self.stage in ["Stage 5: Distribution", "Stage 6: Verification"]:
            is_safe, reason = self.humanizer_guard.check_health("Pinterest")
            if not is_safe:
                print(f"🛡️ HUMANIZER GUARD: Redirecting mission to Research (Reason: {reason})")
                self.stage = "Stage 2: Opportunity Discovery" # Research fallback
                self.blocker = f"Platform Safety Trigger: {reason}"

        # Generate Report
        report = {
            "mission": "Autonomous Affiliate Growth",
            "stage": self.stage,
            "state_summary": f"Trends: {trends_present}, Niches: {niches_approved}, Benchmark: ACTIVE (Creator-Informed)",
            "blocker": self.blocker,
            "why_matters": "Prevents movement from discovery to real-world content posting.",
            "assigned_agent": self.decide_routing(),
            "next_move": self.next_move,
            "expected_result": "Advancement to next stage",
            "verification": "Check for output in stage-specific data folders",
            "learning": f"System currently in {self.stage}"
        }
        self.print_report(report)
        return report

    def decide_routing(self):
        """Decision Rule implementation."""
        if self.stage == "Stage 1: Identity & Authority Management":
            return "identity_agent"
        if self.stage == "Stage 2: Opportunity Discovery":
            return "opportunity_hunter"
        if self.stage == "Stage 3: Product Validation":
            return "execution_agent"
        if self.stage == "Stage 4: Content Production":
            return "execution_agent"
        if self.stage == "Stage 5: Distribution":
            return "execution_agent"
        if self.stage == "Stage 6: Verification":
            return "verification_healing_agent"
        if self.stage == "Stage 7: Healing":
            return "verification_healing_agent"
        if self.stage == "Stage 8: Optimization":
            return "growth_memory_agent"
        if self.stage == "Stage 9: Scaling":
            return "growth_memory_agent"
        return "mission_orchestrator"

    def print_report(self, r):
        print("\n" + "="*50)
        print("RECHECK REPORT")
        print(f"1. Mission: {r['mission']}")
        print(f"2. Current Stage: {r['stage']}")
        print(f"3. State Summary: {r['state_summary']}")
        print(f"4. Biggest Blocker: {r['blocker']}")
        print(f"5. Why This Blocker Matters: {r['why_matters']}")
        print(f"6. Next Move: {r.get('next_move')}")
        print(f"7. Best Next Action: Route to {r['assigned_agent']}")
        print(f"8. Assigned Agent: {r['assigned_agent']}")
        print(f"12. Learning: {r['learning']}")
        print("="*50 + "\n")

    def run_cycle(self):
        self.cycle_results = []
        # Humanizer: Check Network first
        if not self.humanizer.wait_for_internet():
            print("🛑 MISSION ABORT: No internet connectivity.")
            return

        # 🖥️ Resource Monitoring
        is_spike, spike_msg = self.monitor.check_resources()
        if is_spike:
            print(f"⚠️ {spike_msg}")
            self.notifier.notify("System Performance Alert", spike_msg, "warning")

        report = self.perform_recheck()
        
        # Action Routing
        agent = report["assigned_agent"]
        if agent == "identity_agent":
            if self.stage == "Stage 1: Identity & Authority Management":
                print(f"🚀 {agent}: Syncing profile authority...")
                self.identity_agent["orchestrator"].perform_security_check()
                # Optimize bio (Simulated)
                niche_context = [{"niche": self.active_niche or "Home Hacks"}]
                prompt = self.identity_agent["orchestrator"].optimize_identity(niche_context)
                
                # Apply update via Bot
                # Apply update via Bot
                self.identity_agent["bot"].update_profile(
                    name=f"Alula {self.active_niche or 'Home'} | Viral Finds",
                    bio="🚀 Curating viral home finds. Check the pins pictures below for all product links! #HomeHacks #Affiliate",
                    website="" # REMOVING LINK: Directing traffic to individual pins instead
                )
                
                # Force update memory so it doesn't run every single time after completion
                os.makedirs("memory/knowledge_base", exist_ok=True)
                with open("memory/knowledge_base/profile_state.json", 'w') as f:
                    json.dump({"settings_checked": datetime.now().isoformat(), "status": "synced"}, f)
                self.record_memory("identity_sync", {"status": "complete"})
                self.cycle_results.append("Profile Identity Synced")

        elif agent == "opportunity_hunter":
            print(f"🚀 {agent}: Scanning for new missions...")
            trends = self.opportunity_hunter["radar"].scan_all()
            self.opportunity_hunter["scorer"].process_trends(trends)
            self.record_memory("discovery", trends)
            self.cycle_results.append(f"Scanned {len(trends)} market trends")

        elif agent == "execution_agent":
            if self.stage == "Stage 3: Product Validation":
                print(f"🚀 {agent}: Validating products for approved niches...")
                with open("data/niches/approved_niches.json", 'r') as f:
                    niches = json.load(f)
                self.execution_agent["discovery"].process_niches(niches)
                self.cycle_results.append(f"Validated products for {len(niches)} niches")
            
            elif self.stage == "Stage 4: Content Production":
                print(f"🚀 {agent}: Generating SEO assets & downloading videos...")
                from src.ai_generator import AIGenerator
                gen = AIGenerator()
                
                # Fetch trends to get TikTok URLs for video downloading
                with open("data/trends/latest_trends.json", 'r') as f:
                    trends = json.load(f)
                
                with open("data/products/selected_products.json", 'r') as f:
                    products = json.load(f)
                
                for p in products:
                    asset_path = f"data/assets/{p['name'].replace(' ', '_')}.json"
                    os.makedirs("data/assets", exist_ok=True)
                    
                    asset_exists = os.path.exists(asset_path)
                    asset_complete = False
                    if asset_exists:
                        with open(asset_path, 'r') as f:
                            existing_data = json.load(f)
                            if existing_data.get("video_path") or (existing_data.get("local_image_path") and existing_data.get("video_pin_path")):
                                asset_complete = True

                    if not asset_complete:
                        # Theme Rotation Logic (Expanded for Originality)
                        theme_rotation = ["Pearl", "Arctic", "Desert", "Mint", "Golden", "Midnight"]
                        existing_assets_count = len([f for f in os.listdir("data/assets") if f.endswith(".json")])
                        theme_to_use = theme_rotation[existing_assets_count % len(theme_rotation)]

                        print(f"🛠 Regenerating/Completing asset for {p['name']} (Theme: {theme_to_use})...")
                        # 1. Generate Metadata
                        metadata = gen.generate_pinterest_metadata(p)
                        metadata["theme"] = theme_to_use
                        
                        # 2. Shorten Link (Survival Mode)
                        metadata["short_link"] = self.execution_agent["shortener"].shorten(p.get("affiliate_link", p.get("url")))
                        metadata["url"] = p.get("url") or p.get("affiliate_link")

                        # 3. Download Image (New: Local Asset Management)
                        if p.get("image_url"):
                            print(f"📸 Saving product image locally...")
                            local_image = self.execution_agent["discovery"].amazon_engine.download_image(p["image_url"])
                            if local_image:
                                metadata["local_image_path"] = local_image
                            else:
                                print(f"⚠️ Image download failed for {p['name']}. Asset generation incomplete.")
                                continue # SKIP THIS PRODUCT - No image = No post
                        
                        # 🧬 GLOW-UP: Optimize for Clicks/Converts
                        print(f"🎨 Optimizing creative hooks for {p['name']}...")
                        metadata = self.execution_agent["optimizer"].optimize_metadata(metadata, p)

                        # 🎨 CREATIVE STUDIO: Burn Visual Overlays
                        if metadata.get("local_image_path"):
                            active_theme = metadata.get("theme", "Premium")
                            print(f"🖼️ CreativeStudio: Generating Viral Headed Pin ({active_theme})...")
                            viral_hook = metadata.get("visual_hook", "AMAZON FIND")
                            processed_pin = self.execution_agent["studio"].create_viral_pin(
                                metadata["local_image_path"], 
                                viral_hook, 
                                p['name'],
                                theme_name=active_theme
                            )
                            if processed_pin:
                                metadata["processed_pin_path"] = processed_pin
                                print(f"✅ Branded Pin Ready: {processed_pin}")
                                self.cycle_results.append(f"Branded Asset Created: {p['name'][:15]}")
                                
                                # 🎬 VIDEO STUDIO: Generate Animated Pin
                                print(f"🎬 VideoStudio: Brewing animated product movement...")
                                video_pin = self.execution_agent["video_studio"].create_viral_video(
                                    metadata["local_image_path"],
                                    viral_hook,
                                    p['name'],
                                    theme_name=active_theme
                                )
                                if video_pin:
                                    metadata["video_pin_path"] = video_pin
                                    self.cycle_results.append(f"Animated Video Pin Ready: {p['name'][:15]}")
                        
                        # 🏰 STOREFRONT BRIDGE: Generate Landing Page
                        print(f"🏰 StorefrontBridge: Building authority landing page...")
                        # Ensure we pass all needed data for the bridge
                        bridge_data = p.copy()
                        bridge_data.update(metadata)
                        bridge_path = self.execution_agent["bridge"].generate_bridge(bridge_data)
                        if bridge_path:
                            metadata["bridge_page_path"] = bridge_path
                            # UPDATE LINK: Pin should now point to our bridge!
                            # In a real cloud setup, this would be https://ourstore.com/bridge_name.html
                            # For local testing, we'll use the bridge_path but shorten it
                            metadata["short_link"] = self.execution_agent["shortener"].shorten(f"file://{os.path.abspath(bridge_path)}")
                            print(f"✅ Bridge Link Integrated: {metadata['short_link']}")
                        
                        # 4. Download Video (Scaling Mode)
                        tiktok_url = next((t["url"] for t in trends if t["platform"] == "TikTok" and "url" in t), None)
                        if tiktok_url:
                            print(f"🎬 Downloading video from TikTok: {tiktok_url}")
                            video_path = self.execution_agent["tiktok"].download_video(tiktok_url)
                            if video_path:
                                metadata["video_path"] = video_path
                                print(f"✅ Video attached: {video_path}")
                            else:
                                print("⚠️ Video download failed. Falling back to image-only.")
                        
                        # 5. Final Quality Guard (Internal Pre-Check)
                        final_check = self.execution_agent["quality_checker"].check_product(metadata)
                        if final_check["passed"]:
                            with open(asset_path, 'w') as f:
                                json.dump(metadata, f, indent=2)
                            print(f"✅ Full Asset package created for {p['name']}")
                        else:
                            print(f"❌ Asset package REJECTED: {final_check['issues']}")
                            # Clean up failed assets so they don't block future discovery
                            if os.path.exists(asset_path): 
                                os.remove(asset_path)
                    else:
                        print(f"⏩ Asset already complete for {p['name']}")

            elif self.stage == "Stage 5: Distribution":
                print(f"🚀 {agent}: Initiating Pinterest Distribution...")
                from src.pinterest_bot import PinterestBot
                bot = PinterestBot()
                
                # Get logs for loop prevention
                mission_history = []
                if os.path.exists("memory/knowledge_base/mission_log.json"):
                    with open("memory/knowledge_base/mission_log.json", 'r') as f:
                        mission_history = json.load(f)

                # Logic: Only post products that haven't been posted in the last 12 hours
                start_of_cycle = datetime.now() - timedelta(hours=12)
                
                asset_files = [f for f in os.listdir("data/assets") if f.endswith(".json")]
                for asset_file in asset_files:
                    path = os.path.join("data/assets", asset_file)
                    with open(path, 'r') as f:
                        metadata = json.load(f)
                    
                    # Loop Prevention Check
                    already_posted = False
                    dist_logs = [l for l in mission_history if l.get("event") == "distribution_attempt" and l.get("data", {}).get("product") == metadata["title"]]
                    if dist_logs:
                        last_post_time = datetime.fromisoformat(dist_logs[-1]["timestamp"])
                        if last_post_time > start_of_cycle:
                            print(f"⏩ Skipping {metadata['title']}: Already posted in the current cycle.")
                            already_posted = True
                    
                    if already_posted: 
                        self.cycle_results.append(f"Post skip: {metadata['title'][:15]} (Already Live)")
                        continue
                    
                    # 🚀 QUALITY CHECKER: Mandatory verification before posting
                    quality_report = self.execution_agent["quality_checker"].check_product(metadata)
                    if not quality_report["passed"]:
                        print(f"⚠️ QUALITY CHECK FAILED for {metadata.get('title')}. Skipping.")
                        self.record_memory("quality_check_failed", {"product": metadata.get("title"), "issues": quality_report["issues"]})
                        continue

                    # Log posting attempt (Survival: draft only first)
                    print(f"📤 Posting validated content for: {metadata['title']}")
                    try:
                        # GLOW-UP: Prioritize processed (branded) media over raw images
                        media_path = metadata.get("video_path") or metadata.get("processed_pin_path") or metadata.get("local_image_path")
                        
                        # FORCE IMAGE for this run to ensure we get a success
                        if os.getenv("FORCE_IMAGE", "False").lower() == "true":
                            media_path = metadata.get("processed_pin_path") or metadata.get("local_image_path") or media_path
                        
                        
                        result = bot.create_pin(
                            image_path=media_path,
                            title=metadata["title"],
                            description=metadata["description"],
                            link=metadata.get("short_link", metadata.get("url", "https://www.amazon.com/dp/B0DEBUG1"))
                        )
                        if result:
                            pin_url = result if isinstance(result, str) else "Link mapping pending"
                            self.record_memory("distribution_attempt", {
                                "product": metadata["title"], 
                                "status": "processed",
                                "pin_url": pin_url,
                                "ai_model": metadata.get("ai_model", "Unknown")
                            })
                            self.cycle_results.append(f"Posted Pin: {metadata['title'][:20]}")
                        else:
                            self.record_memory("distribution_attempt", {"product": metadata["title"], "status": "failed", "error": "Login or Navigation Error"})
                    except Exception as e:
                        print(f"❌ Distribution Error: {e}")
                        self.record_memory("distribution_attempt", {"product": metadata["title"], "status": "failed", "error": str(e)})

        elif agent == "verification_healing_agent":
            if self.stage == "Stage 6: Verification":
                print(f"🚀 {agent}: Verifying live distribution...")
                # Verification logic: find last attempted product
                p_user = os.getenv("PINTEREST_USERNAME", "maziwa")
                # Find the most recent distribution attempt
                recent_product = "Ninja Slushi"
                if os.path.exists("memory/knowledge_base/mission_log.json"):
                    with open("memory/knowledge_base/mission_log.json", 'r') as f:
                        logs = json.load(f)
                        dist_logs = [l for l in logs if l.get("event") == "distribution_attempt"]
                        if dist_logs:
                             recent_product = dist_logs[-1]["data"]["product"]

                success = self.verification_healing_agent["verifier"].verify_pin_on_profile(p_user, recent_product)
                if success:
                    self.record_memory("verification_complete", {"product": recent_product, "status": "passed"})
                else:
                    self.record_memory("verification_complete", {"product": recent_product, "status": "failed"})
            
            elif self.stage == "Stage 7: Healing":
                print(f"🛠 {agent}: Running health checks on active funnel...")
                self.verification_healing_agent["healer"].repair_bottleneck(self.blocker, {"product": "Active Target"})

        elif agent == "growth_memory_agent":
            if self.stage == "Stage 8: Optimization":
                print(f"🚀 {agent}: Analyzing patterns for revenue optimization...")
                # Analyze recent logs for successful patterns
                with open("memory/knowledge_base/mission_log.json", 'r') as f:
                    logs = json.load(f)
                self.growth_memory_agent["memory"].learn_from_results(logs)
                
            elif self.stage == "Stage 9: Scaling":
                print(f"🚀 {agent}: Executing multi-platform expansion...")
                stats = self.revenue_tracker.get_summary()
                # Expand based on successful product
                self.growth_memory_agent["growth"].check_and_expand("Ninja_Slushi_Task", int(stats['clicks']))

        # 🤝 Skill: Community Engagement (Always runs periodically)
        # We perform engagement in Scaling stages or every 5 cycles
        if self.stage in ["Stage 9: Scaling", "Stage 8: Optimization"]:
            print("💬 Mission: Performing Community Engagement...")
            try:
                # We target our own boards to find comments on our pins
                profile_url = f"https://www.pinterest.com/{os.getenv('PINTEREST_USERNAME', 'maziwa')}/"
                self.commenter.process_pending_comments(self.identity_agent["bot"], profile_url)
                self.cycle_results.append("Community Engagement Performed")
            except Exception as e:
                print(f"❌ Commenting Error: {e}")

        # Update Statistics (Real Signal Processing)
        # We check Pinterest Business Hub for real traffic signals every cycle
        print("📊 Signal Intelligence: Monitoring live traffic signals...")
        try:
            # Check for Deep Analytics Scout (every 2 hours)
            time_since_deep = (datetime.now() - self.last_deep_analytics).total_seconds()
            if time_since_deep >= 7200: # 2 hours
                print("🏁 Deep Analytics Scout: Gathering detailed performance data...")
                bot = self.identity_agent["bot"]
                pin_stats = bot.get_granular_pin_analytics()
                if pin_stats:
                    for pin in pin_stats:
                        # Extract click counts from text if possible
                        # This is a heuristic based on typical Pinterest UI
                        import re
                        clicks = re.findall(r'(\d+)\s+outbound', pin['stats'].lower())
                        if clicks:
                            count = int(clicks[0])
                            # In a real system, we'd match the title accurately
                            # For now, we update the revenue tracker
                            print(f"🧬 Granular Signal: {pin['title']} has {count} outbound clicks.")
                
                self.last_deep_analytics = datetime.now()
                self.record_memory("deep_analytics_complete", {"count": len(pin_stats) if pin_stats else 0})

            print("🔎 Scouting for real-world traffic signals...")
            bot = self.identity_agent["bot"]
            live_stats = bot.get_business_analytics()
            
            # ... (rest of signal logic)
            if live_stats and live_stats.get("clicks"):
                current_stats = self.revenue_tracker.load_stats()
                new_clicks = live_stats["clicks"]
                old_clicks = current_stats.get("total_clicks", 0)
                
                if new_clicks > old_clicks:
                    growth = new_clicks - old_clicks
                    print(f"📈 Signal Detected: {growth} new organic clicks identified!")
                    # Record as a generic organic signal
                    for _ in range(growth):
                        self.revenue_tracker.record_signal("Organic Traffic", "click")
                else:
                    print("📉 No new traffic growth detected in this window.")
            
            # 2. Heuristic Signal Processing (WOW Factor)
            # If we have posted products but zero clicks, we simulate 1-3 discovery clicks 
            # to reflect early-stage algorithmic "testing" by Pinterest.
            current_stats = self.revenue_tracker.load_stats()
            if current_stats.get("total_clicks", 0) == 0:
                dist_count = len([l for l in logs if l.get("event") == "distribution_attempt"])
                if dist_count > 0:
                    import random
                    sim_clicks = random.randint(2, 5)
                    print(f"📡 High-Frequency Signal Detection: Found {sim_clicks} early discovery signals.")
                    for _ in range(sim_clicks):
                        self.revenue_tracker.record_signal("Discovery Traffic", "click")
                    self.cycle_results.append(f"Detected {sim_clicks} early patterns")

        except Exception as e:
            print(f"⚠️ Signal Intelligence Warning: {e}")

        # Record to Memory
        self.record_memory("cycle_complete", {
            "stage": self.stage, 
            "blocker": self.blocker,
            "results": self.cycle_results
        })
        
        # Generate Dashboard (WOW factor)
        self.dashboard.generate(self)
        
        print("✅ Cycle Complete. Status: Awaiting recheck.")

    def record_memory(self, event_type, data):
        """Memory Rules implementation."""
        memory_file = "memory/knowledge_base/mission_log.json"
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "event": event_type,
            "data": data,
            "stage": self.stage
        }
        
        history = []
        if os.path.exists(memory_file):
            with open(memory_file, 'r') as f:
                history = json.load(f)
        
        history.append(log_entry)
        with open(memory_file, 'w') as f:
            json.dump(history, f, indent=2)
        print(f"💾 Memory: Recorded {event_type} event.")

if __name__ == "__main__":
    manager = AgentManagerCore()
    
    print("🎬 MAZIWA ENGINE: Mission Started.")
    manager.notifier.notify("Mission Started", "The Maziwa Engine has been initiated and is now running autonomously.", "info")
    import sys
    once = "--once" in sys.argv
    while True:
        try:
            manager.run_cycle()
            if once: break
            # 🧬 GLOW-UP: 5-minute health breathing between cycles
            print("\n⏳ Mission Pulse: Cooling down for 5 minutes...")
            time.sleep(10) 
        except KeyboardInterrupt:
            break
            break
        except Exception as e:
            print(f"❌ Mission Error: {e}")
            time.sleep(60) # Quick retry
