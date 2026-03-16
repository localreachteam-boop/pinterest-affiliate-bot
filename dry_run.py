import os
import sys
from dotenv import load_dotenv
from src.tiktok_engine import TikTokEngine
from src.amazon_engine import AmazonEngine
from src.ai_generator import AIGenerator
from src.pinterest_bot import PinterestBot

load_dotenv()

def run_dry_run(tiktok_url, amazon_url):
    print("Imports successful...")
    print("🚀 Starting Dry Run Experiment (Pinterest Only)...")
    
    # 1. Initialize Engines
    tiktok = TikTokEngine()
    amazon = AmazonEngine()
    ai = AIGenerator()
    pinterest = PinterestBot()

    # 2. Extract Data
    print("\n--- Phase 1: Data Extraction ---")
    video_path = tiktok.download_video(tiktok_url)
    product_details = amazon.get_product_details(amazon_url)
    
    if "error" in product_details:
        print(f"❌ Error scraping Amazon: {product_details['error']}")
        return

    # 3. Generate Content
    print("\n--- Phase 2: AI Content Generation ---")
    metadata = ai.generate_pinterest_metadata(product_details, tiktok_context="Viral TikTok Video")
    print(f"Generated Pinterest Metadata: {metadata}")
    
    # 4. Post Simulation
    print("\n--- Phase 3: Platform Posting ---")
    print("Ready to post to Pinterest.")
    
    # For dry run, we simulate the link with affiliate ID
    affiliate_id = os.getenv("AMAZON_ASSOCIATE_ID", "default-20")
    final_link = f"{amazon_url}?tag={affiliate_id}"
    
    # pinterest.create_pin(...)

    print("\n✅ Dry Run Logic Complete!")
    print(f"Product: {product_details['title']}")
    print(f"Affiliate Link: {final_link}")

if __name__ == "__main__":
    # Test URLs for Ninja SLUSHi Max XXL
    T_URL = "https://www.tiktok.com/@dadsocial/video/7566656589340478750"
    A_URL = "https://www.amazon.com/Ninja-Performance-Technology-Party-Size-FS605/dp/B0FL9L2CKD/"
    
    run_dry_run(T_URL, A_URL)
