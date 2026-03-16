
import os
import json
from src.amazon_engine import AmazonEngine
from src.ai_generator import AIGenerator

class QualityChecker:
    """
    Skill: Quality Checker 🛡️
    Ensures that products, links, and content meet the mission's high standards
    before they are distributed.
    """
    def __init__(self):
        self.amazon_engine = AmazonEngine()
        self.ai = AIGenerator()
        
    def check_media_quality(self, media_path, is_video=True):
        """
        Uses ffprobe to technically validate media quality.
        """
        import subprocess
        import json
        
        try:
            cmd = [
                'ffprobe', 
                '-v', 'quiet', 
                '-print_format', 'json', 
                '-show_streams', 
                '-show_format', 
                media_path
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                return False, "Failed to analyze media file"
            
            data = json.loads(result.stdout)
            streams = data.get('streams', [])
            
            if is_video:
                video_stream = next((s for s in streams if s['codec_type'] == 'video'), None)
                audio_stream = next((s for s in streams if s['codec_type'] == 'audio'), None)
                
                if not video_stream:
                    return False, "No video stream found"
                
                # Check Resolution (Vertical HD 720x1280 required)
                width = int(video_stream.get('width', 0))
                height = int(video_stream.get('height', 0))
                
                # We expect vertical (height > width)
                if height < 1280 or width < 720:
                    return False, f"Low resolution detected: {width}x{height} (Min 720x1280 required)"
                
                # Check Aspect Ratio (Allow 9:16 specifically)
                ratio = height / width
                if not (1.5 <= ratio <= 1.8): # 9:16 is 1.77, 2:3 is 1.5
                    return False, f"Non-standard aspect ratio: {width}:{height} (Target 9:16 or 2:3)"

                # Check Duration (5s - 180s)
                duration = float(data.get('format', {}).get('duration', 0))
                if duration < 5:
                     return False, f"Video too short ({duration}s, Min 5s required)"
                if duration > 180:
                     return False, f"Video too long for Pinterest ({duration}s, Max 180s allowed)"
                
                # Check Sound (Mandatory)
                if not audio_stream:
                    return False, "Video is silent (No audio stream). Silence = Rejection."
                
                return True, "Professional quality video with audio"
            else:
                # Image Check
                image_stream = next((s for s in streams if s['codec_type'] == 'video'), None)
                if not image_stream:
                    return False, "Not a valid image file"
                
                width = int(image_stream.get('width', 0))
                height = int(image_stream.get('height', 0))
                
                if width < 600: 
                    return False, f"Low image width: {width}px (Min 600px required)"
                
                # Aspect Ratio for Images (2:3 preferred)
                ratio = height / width
                if not (1.2 <= ratio <= 1.8):
                    return False, f"Non-optimized image ratio: {width}:{height} (Target 2:3 or 9:16)"
                    
                return True, "Premium quality image"
                
        except Exception as e:
            return False, f"Hardware Analysis Error: {str(e)}"

    def check_product(self, product_data):
        """
        Performs a full quality check on a product asset package.
        """
        print(f"🧐 Quality Checker: Inspecting '{product_data.get('title', 'Unknown Product')}'...")
        
        results = {
            "passed": True,
            "issues": [],
            "timestamp": None
        }
        
        # 1. Verify Amazon Link & Availability (Existing logic)
        url = product_data.get("url") or product_data.get("affiliate_link")
        short_link = product_data.get("short_link")

        if not url:
            results["passed"] = False
            results["issues"].append("Missing Amazon URL")
        
        # 1b. Validate Product Info
        name = product_data.get("name") or product_data.get("title") or ""
        if "No Title" in name or not name:
            results["passed"] = False
            results["issues"].append("Invalid Product Name ('No Title' detected)")
        
        if not short_link:
            results["passed"] = False
            results["issues"].append("Missing Short Link (Required for Stealth)")
        elif not (short_link.startswith("http://") or short_link.startswith("https://")):
            results["passed"] = False
            results["issues"].append(f"Invalid Short Link Format: {short_link}")

        # Stock Check
        if "is_available" in product_data:
             if not product_data["is_available"]:
                 results["passed"] = False
                 results["issues"].append("Product is Out of Stock (Glow-Up requires In-Stock only)")
        else:
            # Fallback: Treat as risk if not explicitly checked
            results["issues"].append("Warning: Availability not explicitly verified")

        # 2. Advanced Media Quality Check
        video_path = product_data.get("video_path")
        processed_pin = product_data.get("processed_pin_path")
        local_image = product_data.get("local_image_path")
        
        if video_path and os.path.exists(video_path):
             is_ok, msg = self.check_media_quality(video_path, is_video=True)
             if not is_ok:
                 results["passed"] = False
                 results["issues"].append(f"Video Quality: {msg}")
        elif processed_pin and os.path.exists(processed_pin):
             # Deep File Size Check (Prevent 404 Screenshots or 'Empty' frames)
             fsize = os.path.getsize(processed_pin)
             if fsize < 40000: # 40KB is a safe lower bound for a 1000x1500 themed JPG
                 results["passed"] = False
                 results["issues"].append(f"Pin File size too small ({fsize}B) - Likely a failed render or error screenshot")
             else:
                 is_ok, msg = self.check_media_quality(processed_pin, is_video=False)
                 if not is_ok:
                     results["passed"] = False
                     results["issues"].append(f"Processed Pin Quality: {msg}")
        elif local_image and os.path.exists(local_image):
             fsize = os.path.getsize(local_image)
             if fsize < 15000: # 15KB is a realistic min for a detailed product photo
                 results["passed"] = False
                 results["issues"].append(f"Raw Image File size too small ({fsize}B) - Likely an error page screenshot")
             else:
                 is_ok, msg = self.check_media_quality(local_image, is_video=False)
                 if not is_ok:
                     results["passed"] = False
                     results["issues"].append(f"Raw Image Quality: {msg}")
        else:
            results["passed"] = False
            results["issues"].append("No valid local visual assets found to verify quality")

        # 3. Content Score (AI-based review) - Unchanged
        if product_data.get("title") and product_data.get("description"):
            if len(product_data["title"]) < 10:
                results["passed"] = False
                results["issues"].append("Title is too short for SEO")
        
        if results["passed"]:
            print(f"✅ Quality Check PASSED for {product_data.get('title')}")
        else:
            print(f"❌ Quality Check FAILED: {', '.join(results['issues'])}")
            
        return results

    def validate_all_assets(self, assets_dir="data/assets"):
        """
        Batch check all generated assets.
        """
        if not os.path.exists(assets_dir):
            return []
            
        reports = []
        for filename in os.listdir(assets_dir):
            if filename.endswith(".json"):
                path = os.path.join(assets_dir, filename)
                with open(path, 'r') as f:
                    asset = json.load(f)
                
                report = self.check_product(asset)
                reports.append({
                    "file": filename,
                    "report": report
                })
        
        return reports

if __name__ == "__main__":
    checker = QualityChecker()
    # Test with mock data
    sample = {
        "title": "Short",
        "url": "https://www.amazon.com/dp/B0DEBUG1",
        "is_available": False
    }
    print(checker.check_product(sample))
