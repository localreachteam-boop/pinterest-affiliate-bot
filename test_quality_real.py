
from src.skills.quality_checker import QualityChecker
import os
import json

def test_real_media_quality():
    print("🎬 TESTING REAL MEDIA QUALITY")
    checker = QualityChecker()
    
    video_path = "downloads/tiktok/7566656589340478750.mp4"
    if os.path.exists(video_path):
        print(f"\n🔍 Checking Video: {video_path}")
        is_ok, msg = checker.check_media_quality(video_path, is_video=True)
        print(f"Result: {'✅' if is_ok else '❌'} {msg}")
    else:
        print(f"\n⚠️ Video not found at {video_path}. Skipping.")

    # Check an image if exists
    image_paths = ["sessions/pinterest/last_pin_draft.png", "sessions/pinterest/builder_verification.png"]
    for img in image_paths:
        if os.path.exists(img):
            print(f"\n🔍 Checking Image: {img}")
            is_ok, msg = checker.check_media_quality(img, is_video=False)
            print(f"Result: {'✅' if is_ok else '❌'} {msg}")
            
    # Mock Full Product Check
    print("\n📦 Full Product Quality Check (Mock)")
    product = {
        "title": "Professional Tool Set",
        "url": "https://www.amazon.com/dp/B0BNHNG5CY",
        "video_path": video_path,
        "is_available": True
    }
    report = checker.check_product(product)
    print(f"Final Decision: {'🚀 POST IT' if report['passed'] else '🛑 REJECT'}")

if __name__ == "__main__":
    test_real_media_quality()
