"""
Enhanced TikTok Engine with Proxy Rotation
Fixes IP blocking by rotating through multiple proxies
"""
import os
import random
import time
import requests
from bs4 import BeautifulSoup
import re
from dotenv import load_dotenv

load_dotenv()

class ProxyManager:
    """
    Manages proxy rotation to avoid IP blocking
    """
    def __init__(self):
        self.proxies = []
        self.current_index = 0
        self.failed_proxies = set()
        self._load_proxies()
    
    def _load_proxies(self):
        """Load proxies from environment and free proxy lists"""
        # Primary: Direct connection (no proxy) - try this first
        self.proxies.append(None)
        
        # Secondary: Use configured proxy from .env
        env_proxy = os.getenv("PROXY_URL")
        if env_proxy:
            self.proxies.append(env_proxy)
        
        # Add scraped proxies as fallback
        free_proxies = self._fetch_free_proxies()
        self.proxies.extend(free_proxies)
        
        print(f"🔄 Proxy Manager: Loaded {len(self.proxies)} connection options")
    
    def _fetch_free_proxies(self):
        """Fetch free proxies from public lists"""
        proxies = []
        
        # Try multiple free proxy sources
        sources = [
            "https://api.proxyscrape.com/v2/?protocol=http&timeout=3000&limit=10",
            "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt",
        ]
        
        for url in sources:
            try:
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    for line in response.text.split('\n'):
                        line = line.strip()
                        if line and not line.startswith('#'):
                            # Validate proxy format
                            if ':' in line:
                                proxies.append(line)
            except Exception as e:
                continue
        
        return proxies[:5]  # Limit to 5 to avoid bad proxies
    
    def get_next_proxy(self):
        """Get next available proxy, cycling through the list"""
        if not self.proxies:
            return None
        
        # Try up to 3 proxies
        for _ in range(min(3, len(self.proxies))):
            proxy = self.proxies[self.current_index]
            self.current_index = (self.current_index + 1) % len(self.proxies)
            
            if proxy not in self.failed_proxies:
                return proxy
        
        return None
    
    def mark_proxy_failed(self, proxy):
        """Mark a proxy as failed and remove from rotation"""
        if proxy:
            self.failed_proxies.add(proxy)
            print(f"❌ Proxy marked failed: {proxy}")
    
    def get_proxies_dict(self):
        """Get proxies in requests format"""
        proxy = self.get_next_proxy()
        if proxy:
            # Ensure proxy has proper scheme
            if not proxy.startswith('http'):
                proxy = f"http://{proxy}"
            return {"http": proxy, "https": proxy}
        return None


class TikTokEngineV2:
    """
    Enhanced TikTok Engine with multiple download methods and proxy rotation
    """
    def __init__(self, download_dir="downloads/tiktok"):
        self.download_dir = download_dir
        os.makedirs(self.download_dir, exist_ok=True)
        self.proxy_manager = ProxyManager()
        
        # User agents for rotation
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/122.0.0.0 Safari/537.36",
            "Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148 Safari/604.1",
            "Mozilla/5.0 (Linux; Android 13; SM-S918B) AppleWebKit/537.36 Chrome/122.0.0.0 Mobile Safari/537.36",
        ]
    
    def _get_random_ua(self):
        """Get random user agent"""
        return random.choice(self.user_agents)
    
    def extract_video_id(self, url):
        """Extract video ID from TikTok URL"""
        match = re.search(r'/video/(\d+)', url)
        return match.group(1) if match else None
    
    def download_video(self, url):
        """
        Download TikTok video with proxy rotation and multiple methods
        """
        video_id = self.extract_video_id(url)
        if not video_id:
            print(f"❌ Invalid TikTok URL: {url}")
            return None
        
        file_path = os.path.join(self.download_dir, f"{video_id}.mp4")
        
        # Check cache
        if os.path.exists(file_path):
            print(f"📦 Video {video_id} already exists")
            return file_path
        
        print(f"🎬 TikTok V2: Downloading {video_id} with proxy rotation...")
        
        # Try multiple methods
        methods = [
            ("yt-dlp", self._download_yt_dlp),
            ("ssstik", self._download_ssstik),
            ("tikmate", self._download_tikmate),
            ("playwright", self._download_playwright),
        ]
        
        for method_name, method_func in methods:
            try:
                print(f"  📡 Trying {method_name}...")
                result = method_func(url, file_path)
                if result:
                    print(f"  ✅ Success with {method_name}")
                    return result
            except Exception as e:
                print(f"  ⚠️ {method_name} failed: {str(e)[:50]}")
                continue
        
        print(f"❌ All methods exhausted for {video_id}")
        return None
    
    def _download_yt_dlp(self, url, file_path):
        """Download using yt-dlp with proxy rotation"""
        import subprocess
        
        proxy = self.proxy_manager.get_next_proxy()
        
        cmd = [
            "yt-dlp",
            "-o", file_path,
            "--no-part",
            "--user-agent", self._get_random_ua(),
            "--add-header", "Referer:https://www.tiktok.com/",
            "--no-check-certificate",
            url
        ]
        
        if proxy:
            cmd.extend(["--proxy", proxy])
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0 and os.path.exists(file_path):
            return file_path
        
        if proxy:
            self.proxy_manager.mark_proxy_failed(proxy)
        
        return None
    
    def _download_ssstik(self, url, file_path):
        """Download via ssstik.io API - with enhanced retry logic"""
        import time
        
        # Try multiple endpoints
        endpoints = [
            "https://ssstik.io/api/video/link",
            "https://ssstik.io/abc",
        ]
        
        headers = {
            "User-Agent": self._get_random_ua(),
            "Accept": "*/*",
            "Accept-Language": "en-US,en;q=0.9",
            "Origin": "https://ssstik.io",
            "Referer": "https://ssstik.io/",
        }
        
        for endpoint in endpoints:
            try:
                proxies = self.proxy_manager.get_proxies_dict()
                
                # First get the page to extract tokens
                response = requests.get(
                    "https://ssstik.io/",
                    headers=headers,
                    proxies=proxies,
                    timeout=15
                )
                
                if response.status_code != 200:
                    continue
                
                # Extract the video URL from response
                # This is simplified - in production you'd need to parse the HTML
                data = {"url": url}
                
                api_response = requests.post(
                    endpoint,
                    data=data,
                    headers=headers,
                    proxies=proxies,
                    timeout=30
                )
                
                if api_response.status_code == 200:
                    try:
                        result = api_response.json()
                        video_url = result.get('video') or result.get('data', {}).get('video')
                        if video_url:
                            # Download video
                            resp = requests.get(video_url, stream=True, proxies=proxies, timeout=60)
                            if resp.status_code == 200:
                                with open(file_path, 'wb') as f:
                                    for chunk in resp.iter_content(chunk_size=8192):
                                        f.write(chunk)
                                return file_path
                    except:
                        pass
                        
            except Exception as e:
                print(f"  ⚠️ ssstik attempt failed: {str(e)[:30]}")
        
        return None
    
    def _download_tikmate(self, url, file_path):
        """Download via tikmate.me API"""
        api_url = "https://api.tikmate.me/api/parse"
        
        headers = {
            "User-Agent": self._get_random_ua(),
            "Content-Type": "application/x-www-form-urlencoded",
        }
        
        proxies = self.proxy_manager.get_proxies_dict()
        
        data = {"url": url}
        
        response = requests.post(api_url, data=data, headers=headers, proxies=proxies, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            video_url = data.get('video')
            if video_url:
                resp = requests.get(video_url, stream=True, proxies=proxies, timeout=60)
                if resp.status_code == 200:
                    with open(file_path, 'wb') as f:
                        for chunk in resp.iter_content(chunk_size=8192):
                            f.write(chunk)
                    return file_path
        
        return None
    
    def _download_playwright(self, url, file_path):
        """Download via Playwright interception"""
        from playwright.sync_api import sync_playwright
        
        proxy = self.proxy_manager.get_next_proxy()
        
        # Format proxy for Playwright
        playwright_proxy = None
        if proxy:
            # Ensure proper format
            if not proxy.startswith('http'):
                proxy = f"http://{proxy}"
            playwright_proxy = {"server": proxy}
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            
            context_options = {
                "user_agent": self._get_random_ua(),
            }
            
            if playwright_proxy:
                context_options["proxy"] = playwright_proxy
            
            context = browser.new_context(**context_options)
            page = context.new_page()
            
            video_url = [None]
            
            def handle_request(request):
                if ".mp4" in request.url and not video_url[0]:
                    video_url[0] = request.url
            
            page.on("request", handle_request)
            page.goto(url, wait_until="networkidle", timeout=30000)
            
            time.sleep(2)  # Wait for video to load
            
            if video_url[0]:
                # Format proxy for requests
                req_proxy = None
                if proxy:
                    if not proxy.startswith('http'):
                        proxy = f"http://{proxy}"
                    req_proxy = {"http": proxy, "https": proxy}
                
                resp = requests.get(video_url[0], stream=True, timeout=60, proxies=req_proxy)
                if resp.status_code == 200:
                    with open(file_path, 'wb') as f:
                        for chunk in resp.iter_content(chunk_size=8192):
                            f.write(chunk)
                    browser.close()
                    return file_path
            
            browser.close()
        
        return None


if __name__ == "__main__":
    engine = TikTokEngineV2()
    
    # Test with a sample URL (replace with actual)
    test_url = "https://www.tiktok.com/@kaelimaee/video/7338048255959043374"
    
    print(f"Testing download: {test_url}")
    path = engine.download_video(test_url)
    print(f"Result: {path}")
