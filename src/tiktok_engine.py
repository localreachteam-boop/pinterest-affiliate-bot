import requests
from bs4 import BeautifulSoup
import re
import os

class TikTokEngine:
    """
    Engine to handle TikTok video downloading and watermark removal logic.
    Note: Real-world implementations often use third-party scraping APIs for TikTok 
    due to their aggressive bot detection.
    """
    def __init__(self, download_dir="downloads/tiktok"):
        self.download_dir = download_dir
        os.makedirs(self.download_dir, exist_ok=True)
        self.proxy_url = os.getenv("PROXY_URL")

    def extract_video_id(self, url):
        """Extracts the video ID from a TikTok URL."""
        match = re.search(r'/video/(\d+)', url)
        return match.group(1) if match else None

    def download_video(self, url):
        """
        Downloads a TikTok video with advanced stealth and fallback logic.
        """
        video_id = self.extract_video_id(url)
        if not video_id:
            print(f"Invalid TikTok URL: {url}")
            return None
        
        file_path = os.path.join(self.download_dir, f"{video_id}.mp4")
        
        if os.path.exists(file_path):
            print(f"Video {video_id} already exists.")
            return file_path

        print(f"🎬 Downloading TikTok: {video_id} (Proprietary Stealth Mode)...")
        
        import subprocess
        try:
            # TRY 1: Enhanced yt-dlp with specific User-Agent and Headers
            # Moving to a more 'human' user-agent
            cmd = [
                "yt-dlp",
                "-o", file_path,
                "--no-part",
                "--user-agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
                "--add-header", "Referer:https://www.tiktok.com/",
                "--add-header", "Accept:text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
                url
            ]
            if self.proxy_url:
                cmd.extend(["--proxy", self.proxy_url])
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"✅ yt-dlp Success: {file_path}")
                return file_path
            else:
                print(f"⚠️ yt-dlp Blocked: {result.stderr.splitlines()[-1] if result.stderr else 'Unknown Error'}")
                
            # TRY 2: Playwright Interception Fallback (Glow-Up Exclusive)
            print("🕒 Attempting Playwright Stream Interception...")
            from playwright.sync_api import sync_playwright
            
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                context = browser.new_context(
                    user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 14_8 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.2 Mobile/15E148 Safari/604.1",
                    proxy={"server": self.proxy_url} if self.proxy_url else None
                )
                page = context.new_page()
                
                video_url = [None]
                def handle_request(request):
                    if ".mp4" in request.url or "video_id" in request.url:
                        if not video_url[0]:
                            video_url[0] = request.url
                
                page.on("request", handle_request)
                page.goto(url, wait_until="networkidle")
                
                if video_url[0]:
                    print(f"🎯 Intercepted Stream: {video_url[0][:50]}...")
                    # Download the intercepted stream
                    import requests
                    proxies = {"http": self.proxy_url, "https": self.proxy_url} if self.proxy_url else None
                    resp = requests.get(video_url[0], stream=True, timeout=30, proxies=proxies)
                    if resp.status_code == 200:
                        with open(file_path, 'wb') as f:
                            for chunk in resp.iter_content(chunk_size=8192):
                                f.write(chunk)
                        browser.close()
                        return file_path
                
                browser.close()
                
        except Exception as e:
            print(f"❌ Comprehensive Download failure: {str(e)}")
            
        return None

if __name__ == "__main__":
    engine = TikTokEngine()
    test_url = "https://www.tiktok.com/@user/video/1234567890123456789"
    path = engine.download_video(test_url)
    print(f"Saved to: {path}")
