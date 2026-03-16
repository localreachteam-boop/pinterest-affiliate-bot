import os
import json
import requests
from src.tiktok_engine import TikTokEngine
from src.amazon_engine import AmazonEngine
from src.skills.quality_checker import QualityChecker

class MediaHarvester:
    """
    Skill: Media Harvester 💠
    Specializes in extracting and generating ultra-high-quality (4K/HD) visual assets.
    Handles fallback to AI generation if original assets are low fidelity.
    """
    def __init__(self):
        self.tiktok = TikTokEngine()
        self.amazon = AmazonEngine()
        self.quality = QualityChecker()
        self.assets_dir = "data/assets/images"
        os.makedirs(self.assets_dir, exist_ok=True)

    def harvest_premium_assets(self, product_data, tiktok_url=None):
        """
        Main entry point for securing Glow-Up quality media.
        """
        report = {
            "video_path": None,
            "image_path": None,
            "origin": "original",
            "fidelity": "High"
        }

        # 1. Attempt TikTok Video Download (Stealth Mode)
        if tiktok_url:
            print(f"💠 Harvester: Attempting premium video extraction from {tiktok_url}...")
            video_path = self.tiktok.download_video(tiktok_url)
            if video_path:
                is_ok, msg = self.quality.check_media_quality(video_path, is_video=True)
                if is_ok:
                    report["video_path"] = video_path
                else:
                    print(f"⚠️ Video quality rejected: {msg}")

        # 2. Attempt Amazon High-Res extraction
        amazon_url = product_data.get("url") or product_data.get("affiliate_link")
        if amazon_url and not report["video_path"]:
            print(f"💠 Harvester: Exploring Amazon for ultra-res landing images...")
            # We already have image_url in product_data if scraped, but let's ensure it's SL1500
            img_url = product_data.get("image_url")
            if img_url and "_SL" in img_url:
                # Force SL1500 or higher if possible
                import re
                img_url = re.sub(r'_SL\d+_', '_SL1500_', img_url)
            
            if img_url:
                local_img = self.amazon.download_image(img_url)
                if local_img:
                    is_ok, msg = self.quality.check_media_quality(local_img, is_video=False)
                    if is_ok:
                        report["image_path"] = local_img
                    else:
                        print(f"⚠️ Image quality rejected: {msg}")

        # 3. GLOW-UP FALLBACK: AI Generation
        # If no high-quality assets found, we CREATE them using our specialized tool.
        if not report["video_path"] and not report["image_path"]:
            print("🎨 Harvester: Quality Threshold Not Met. Triggering AI Vision Generation...")
            # This would be handled by the AgentManager calling the generate_image tool
            # because the harvester doesn't have direct access to the tool calling layer.
            report["origin"] = "AI_GENERATED"
            report["fidelity"] = "Premium"

        return report

if __name__ == "__main__":
    h = MediaHarvester()
    # Test logic
