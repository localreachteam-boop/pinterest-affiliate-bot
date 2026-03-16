from playwright.sync_api import sync_playwright
import sys
import os
import requests
import json

def validate_security(url):
    """Ensures the link is secure and not a phishing/malicious domain."""
    from urllib.parse import urlparse
    parsed = urlparse(url)
    if parsed.scheme != "https":
        return False, "Insecure protocol (HTTP)"
    trusted_domains = ["amazon.com", "amzn.to", "tiktok.com", "pinterest.com", "tinyurl.com", "bit.ly"]
    if not any(domain in parsed.netloc for domain in trusted_domains):
        return False, f"Untrusted domain: {parsed.netloc}"
    return True, "Secure"

def harvest_high_res(url, save_path="data/harvested"):
    is_secure, msg = validate_security(url)
    if not is_secure:
        print(f"🛡️ Security Alert: {msg}")
        return None

    os.makedirs(save_path, exist_ok=True)
    print(f"💠 GlowHarvest: Securing high-fidelity assets from {url}...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            viewport={'width': 2560, 'height': 1440},
            device_scale_factor=2
        )
        page = context.new_page()
        
        try:
            # Use 'commit' for faster entry, then wait for content
            page.goto(url, wait_until="commit", timeout=45000)
            page.wait_for_timeout(5000) # Allow JS to settle
            
            # 1. Specialized Amazon High-Res extraction
            if "amazon.com" in url:
                img_data = page.evaluate('() => document.querySelector("#landingImage")?.getAttribute("data-a-dynamic-image")')
                if img_data:
                    urls = json.loads(img_data)
                    best_url = sorted(urls.items(), key=lambda x: x[1][0]*x[1][1], reverse=True)[0][0]
                    best_url = best_url.split("._")[0] + "._SL1500_.jpg" # Force Ultra-HD
                    
                    resp = requests.get(best_url, headers={"User-Agent": "Mozilla/5.0"})
                    if resp.status_code == 200:
                        target = os.path.join(save_path, "amazon_ultra_res.jpg")
                        with open(target, 'wb') as f: f.write(resp.content)
                        print(f"✅ Ultra-HD Amazon Asset Secured: {target}")
                        return target

            # 2. Fallback: High-DPI Screenshot (If extraction fails or for unknown sites)
            print("📸 Falling back to High-DPI Page Capture...")
            target = os.path.join(save_path, "high_dpi_capture.png")
            page.screenshot(path=target, full_page=False)
            print(f"✅ High-DPI Capture Secured: {target}")
            return target

        except Exception as e:
            print(f"❌ GlowHarvest Failed: {str(e)}")
        finally:
            browser.close()

if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "https://www.amazon.com/dp/B0FL9L2CKD/"
    harvest_high_res(url)
