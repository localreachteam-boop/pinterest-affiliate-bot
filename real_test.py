import os
import sys
from dotenv import load_dotenv
from src.tiktok_engine import TikTokEngine
from src.amazon_engine import AmazonEngine
from src.ai_generator import AIGenerator
from src.pinterest_bot import PinterestBot

load_dotenv()

def run_real_test():
    print("🔥 RUNNING REAL PIPELINE TEST...")
    
    # 1. URLs from manual_refactor_package.md
    T_URL = "https://www.tiktok.com/@dadsocial/video/7566656589340478750"
    A_URL = "https://www.amazon.com/Ninja-Performance-Technology-Party-Size-FS605/dp/B0FL9L2CKD/"
    
    # 2. Setup Engines
    print("\n--- Init Engines ---")
    tiktok = TikTokEngine(download_dir="downloads/tiktok")
    amazon = AmazonEngine()
    ai = AIGenerator()
    pinterest = PinterestBot()

    # 3. Step 1: Real TikTok Download
    print("\n--- Step 1: TikTok Download ---")
    video_path = tiktok.download_video(T_URL)
    if not video_path:
        print("❌ TikTok Download Failed. Stopping.")
        return

    # 4. Step 2: Real Amazon Scrape
    print("\n--- Step 2: Amazon Scraping ---")
    product_details = amazon.get_product_details(A_URL)
    if "error" in product_details:
        print(f"❌ Amazon Scrape Failed: {product_details['error']}")
        # Fallback details for testing if needed
    else:
        print(f"✅ Scraped: {product_details['title'][:50]}...")

    # 5. Step 3: AI Metadata Generation
    print("\n--- Step 3: AI Generation ---")
    metadata = ai.generate_pinterest_metadata(product_details, tiktok_context="Viral Product Review")
    print(f"✅ Metadata Generated: {metadata.get('title')}")

    # 6. Step 4: Browser Posting Simulation
    print("\n--- Step 4: Pinterest Posting (Visual Mode) ---")
    print("This will open a browser window using your saved session.")
    print("It will prepare the Pin but NOT click 'Publish' automatically for safety.")
    
    pinterest.create_pin(
        image_path=video_path,
        title=metadata.get('title', 'Summer Kitchen Hack!'),
        description=metadata.get('description', 'Check this out! #amazonfinds'),
        link=f"{A_URL}?tag={os.getenv('AMAZON_ASSOCIATE_ID', 'test-20')}"
    )

    print("\n✅ Real Test Pipeline Finished!")

if __name__ == "__main__":
    run_real_test()
