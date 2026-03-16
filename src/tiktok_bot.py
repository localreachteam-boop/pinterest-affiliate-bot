from playwright.sync_api import sync_playwright
import time
import os

class TikTokBot:
    """
    Skill: TikTok Authentication & Interaction 🎵
    Follows HUMANIZER_GUARD rules for safe TikTok automation.
    """
    def __init__(self, username=None, password=None):
        self.username = username or os.getenv("TIKTOK_USERNAME")
        self.password = password or os.getenv("TIKTOK_PASSWORD")
        self.session_dir = os.path.join(os.getcwd(), "sessions/tiktok")
        os.makedirs(self.session_dir, exist_ok=True)
        self.base_url = "https://www.tiktok.com"
        
        from src.skills.session_manager import SessionManager
        from src.skills.humanizer import Humanizer
        from src.skills.humanizer_guard import HumanizerGuard
        self.session_manager = SessionManager(platform="tiktok")
        self.humanizer = Humanizer()
        self.humanizer_guard = HumanizerGuard()

    def login(self, page, context):
        """Performs login only if session is invalid."""
        print(f"📡 TikTok: Verifying session state for {self.username}...")
        
        # 1. Attempt Cookie Injection
        self.session_manager.load_cookies(context)
        
        # 2. Check if ALREADY logged in
        if self.session_manager.is_session_valid(page, 'div[data-e2e="profile-icon"]'):
            self.session_manager.save_cookies(context)
            return True

        print("🔑 TikTok: Session expired or missing. Attempting login flow...")
        try:
            # 3. Safe Load Login Page
            if not self.humanizer.safe_load(page, f"{self.base_url}/login/phone-or-email/email"):
                if self.session_manager.is_session_valid(page, 'div[data-e2e="profile-icon"]'):
                    return True
                return False
            
            self.humanizer.human_delay(2, 5)
            
            # Check if we are already logged in after navigation (redirect)
            if self.session_manager.is_session_valid(page, 'div[data-e2e="profile-icon"]'):
                return True

            # TikTok uses iframe or specific selectors for login
            # Click "Use phone / email / username" option if present
            try:
                login_option = page.query_selector('a[href*="phone-or-email"]')
                if login_option:
                    login_option.click()
                    self.humanizer.human_delay(2, 4)
            except:
                pass
            
            # Email field
            email_selectors = [
                'input[name="username"]', 
                'input[placeholder*="Email"]',
                'input[type="text"]'
            ]
            for selector in email_selectors:
                el = page.query_selector(selector)
                if el and el.is_visible():
                    self.humanizer.human_type(el, self.username)
                    break
            
            self.humanizer.human_delay(1, 2)
                    
            # Password field
            pw_selectors = [
                'input[type="password"]',
                'input[placeholder*="Password"]'
            ]
            for selector in pw_selectors:
                pw_el = page.query_selector(selector)
                if pw_el and pw_el.is_visible():
                    self.humanizer.human_type(pw_el, self.password)
                    break
            
            self.humanizer.human_delay(1, 4)
            
            # Submit button
            submit_selectors = [
                'button[type="submit"]',
                'button[data-e2e="login-button"]',
                'div[role="button"]:has-text("Log in")'
            ]
            for selector in submit_selectors:
                btn = page.query_selector(selector)
                if btn:
                    btn.click()
                    break
            
            # Wait for login confirmation
            self.humanizer.human_delay(5, 10)
            
            if self.session_manager.is_session_valid(page, 'div[data-e2e="profile-icon"]'):
                print("🚀 TikTok: Successfully logged in!")
                self.session_manager.save_cookies(context)
                return True
            else:
                raise Exception("Authentication Failed: Profile icon not found.")
                
        except Exception as e:
            msg = str(e)
            print(f"❌ TikTok Login failed: {msg}")
            
            # Report to Humanizer Guard
            signal = "Authentication Failure"
            if "Timeout" in msg: signal = "Page Load Timeout / Friction"
            if "captcha" in msg.lower(): signal = "Captcha / Human Verification"
            if "automation" in msg.lower(): signal = "Automation Detected"
            if "verify" in msg.lower(): signal = "Phone Verification Required"
            
            report = self.humanizer_guard.report_risk("TikTok", "Login", signal)
            self.humanizer_guard.print_report(report)
            
            page.screenshot(path="sessions/tiktok/debug_login_error.png")
            return False

    def get_account_stats(self):
        """
        Retrieves account statistics (followers, following, likes).
        Useful for growth tracking.
        """
        # Check Health first
        is_safe, reason = self.humanizer_guard.check_health("TikTok")
        if not is_safe:
            print(f"🛡️ TikTok Guard: Stats check aborted. {reason}")
            return None

        with sync_playwright() as p:
            user_data_dir = os.path.join(self.session_dir, "browser_data")
            
            headless_env = os.getenv("HEADLESS_BROWSER", "True").lower() == "true"
            
            browser_context = p.chromium.launch_persistent_context(
                user_data_dir,
                headless=headless_env,
                slow_mo=1000,
                viewport={'width': 1280, 'height': 800}
            )
            
            page = browser_context.pages[0] if browser_context.pages else browser_context.new_page()
            
            if not self.login(page, browser_context):
                browser_context.close()
                return None
            
            print(f"📊 TikTok: Fetching account stats...")
            try:
                # Navigate to profile
                profile_url = f"{self.base_url}/@{self.username}"
                if not self.humanizer.safe_load(page, profile_url):
                    browser_context.close()
                    return None
                
                self.humanizer.human_delay(3, 6)
                
                # Extract stats
                stats = {
                    "followers": "N/A",
                    "following": "N/A",
                    "likes": "N/A"
                }
                
                # TikTok stats are usually in specific divs with data attributes
                try:
                    stats_containers = page.query_selector_all('strong[data-e2e*="count"]')
                    if len(stats_containers) >= 3:
                        stats["following"] = stats_containers[0].inner_text()
                        stats["followers"] = stats_containers[1].inner_text()
                        stats["likes"] = stats_containers[2].inner_text()
                except:
                    print("⚠️ Could not parse stats. Page structure may have changed.")
                
                page.screenshot(path="sessions/tiktok/profile_stats.png")
                print(f"✅ TikTok Stats: {stats}")
                
                browser_context.close()
                return stats
                
            except Exception as e:
                print(f"❌ TikTok Stats Error: {e}")
                page.screenshot(path="sessions/tiktok/stats_error.png")
                browser_context.close()
                return None

    def check_trending_sounds(self):
        """
        Checks trending sounds/music for content ideas.
        """
        is_safe, reason = self.humanizer_guard.check_health("TikTok")
        if not is_safe:
            print(f"🛡️ TikTok Guard: Trending check aborted. {reason}")
            return []

        with sync_playwright() as p:
            user_data_dir = os.path.join(self.session_dir, "browser_data")
            
            browser_context = p.chromium.launch_persistent_context(
                user_data_dir,
                headless=os.getenv("HEADLESS_BROWSER", "True") == "True"
            )
            
            page = browser_context.pages[0] if browser_context.pages else browser_context.new_page()
            
            if not self.login(page, browser_context):
                browser_context.close()
                return []
            
            print(f"🎵 TikTok: Checking trending sounds...")
            try:
                # Navigate to discover/trending
                if not self.humanizer.safe_load(page, f"{self.base_url}/discover"):
                    browser_context.close()
                    return []
                
                self.humanizer.human_delay(3, 6)
                self.humanizer.human_scroll(page)
                self.humanizer.human_delay(2, 4)
                
                # Extract trending items
                trending = []
                # This is a simplified extraction - real implementation would parse actual trending data
                page.screenshot(path="sessions/tiktok/trending_snapshot.png")
                print("✅ TikTok: Trending data captured (screenshot saved)")
                
                browser_context.close()
                return trending
                
            except Exception as e:
                print(f"❌ TikTok Trending Error: {e}")
                browser_context.close()
                return []


if __name__ == "__main__":
    import sys
    bot = TikTokBot()
    
    if "--manual-login" in sys.argv:
        print("\n" + "!"*50)
        print("💡 TIKTOK MANUAL LOGIN MODE ACTIVATED")
        print("1. A browser window will open.")
        print("2. Please log in to TikTok normally (handle CAPTCHAs/phone verification if they appear).")
        print("3. Stay on the home page once logged in.")
        print("4. Maziwa Engine will detect the login and save your session automatically.")
        print("!"*50 + "\n")
        
        with sync_playwright() as p:
            user_data_dir = os.path.join(bot.session_dir, "browser_data")
            browser_context = p.chromium.launch_persistent_context(
                user_data_dir,
                headless=False,
                args=["--start-maximized"],
                slow_mo=500
            )
            page = browser_context.pages[0] if browser_context.pages else browser_context.new_page()
            
            try:
                print("📡 Navigating to TikTok...")
                page.goto("https://www.tiktok.com/login/", wait_until="load", timeout=60000)
                
                print("⏳ Waiting for you to complete login... (Timeout: 10 minutes)")
                logged_in_selector = 'div[data-e2e="profile-icon"]'
                
                try:
                    page.wait_for_selector(logged_in_selector, timeout=600000)
                    print("\n🎉 LOGIN DETECTED!")
                    time.sleep(5)
                    bot.session_manager.save_cookies(browser_context)
                    print("✅ Session cookies saved to sessions/tiktok/cookies.json")
                except:
                    print("\n❌ Login detection timed out. Did you log in successfully?")
                    input("Press Enter here if you are logged in and want to save the session...")
                    bot.session_manager.save_cookies(browser_context)
                    print("✅ Session saved via manual override.")
                    
            except Exception as e:
                print(f"❌ Error during manual login browser session: {e}")
            
            browser_context.close()
            print("👋 Browser closed. You can now run the autonomous manager.")
    
    elif "--stats" in sys.argv:
        stats = bot.get_account_stats()
        if stats:
            print(f"\n📊 Your TikTok Stats:")
            for key, value in stats.items():
                print(f"  {key.title()}: {value}")
    
    elif "--trending" in sys.argv:
        bot.check_trending_sounds()
    
    else:
        print("TikTok Bot Ready. Use --manual-login to authenticate, --stats to check account, --trending for sounds.")
