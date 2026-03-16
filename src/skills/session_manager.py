import json
import os
from playwright.sync_api import sync_playwright

class SessionManager:
    """
    Skill: Session Persistence 🍪
    Bypasses login screens by managing and injecting browser cookies.
    """
    def __init__(self, platform="pinterest"):
        self.platform = platform
        self.session_dir = f"sessions/{platform}"
        self.cookies_path = os.path.join(self.session_dir, "cookies.json")
        os.makedirs(self.session_dir, exist_ok=True)

    def save_cookies(self, context):
        """Saves current browser cookies to file."""
        print(f"🍪 Session: Saving cookies for {self.platform}...")
        cookies = context.cookies()
        with open(self.cookies_path, 'w') as f:
            json.dump(cookies, f, indent=2)
        return True

    def load_cookies(self, context):
        """Injects saved cookies into a browser context."""
        if os.path.exists(self.cookies_path):
            print(f"🍪 Session: Found saved session for {self.platform}. Injecting...")
            with open(self.cookies_path, 'r') as f:
                cookies = json.load(f)
            context.add_cookies(cookies)
            return True
        print(f"⚠️ Session: No saved session found for {self.platform}.")
        return False

    def is_session_valid(self, page, check_selector=None, allow_navigation=True):
        """Verifies if the current session is still active."""
        try:
            # If no selector, use defaults
            selectors = [check_selector] if check_selector else [
                'div[data-test-id="header-profile-icon"]',
                'div[data-test-id="search-box-input"]',
                'button[data-test-id="create-button"]',
                '[aria-label="Accounts and more"]',
                '.businessHeader', # Business Hub
                'text=Business Hub',
                'text=Alula_Stores', # High-fidelity check
                'div[data-test-id="header-menu-button"]'
            ]
            
            # 1. Handle Navigation
            if allow_navigation:
                if page.url == "about:blank" or "login" in page.url:
                    print(f"📡 Session: Navigating to {self.platform} home to verify session...")
                    page.goto(f"https://www.{self.platform}.com/", wait_until="commit", timeout=20000)
            
            # 2. Settle Time (Wait for JS to render authenticated state)
            page.wait_for_timeout(2000)
            
            # 3. Check Selectors
            for selector in selectors:
                if selector:
                    try:
                        if page.query_selector(selector):
                            print(f"✅ Session: {self.platform} session is ACTIVE (found {selector}).")
                            return True
                    except: continue
            
            # 4. Final Fallback: Check if URL changed away from login
            current_url = page.url.lower()
            if "login" not in current_url and ("business/hub" in current_url or "pinterest.com/business/" in current_url or len(current_url) > 25):
                 print(f"✅ Session: {self.platform} session assumed active (URL: {current_url})")
                 return True

            print(f"❌ Session: {self.platform} session has EXPIRED or not detected.")
            return False
        except Exception as e:
            print(f"⚠️ Session Check Error: {e}")
            return False

if __name__ == "__main__":
    sm = SessionManager()
    print(f"Cookies path: {sm.cookies_path}")
