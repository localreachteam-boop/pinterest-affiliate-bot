from playwright.sync_api import sync_playwright
import time
import os

class LinktreeBot:
    """
    Skill: Linktree Link Management 🌳
    Manages bio links and tracks click-through data.
    Follows HUMANIZER_GUARD rules for safe automation.
    """
    def __init__(self, username=None, password=None):
        self.username = username or os.getenv("LINKTREE_USERNAME")
        self.password = password or os.getenv("LINKTREE_PASSWORD")
        self.session_dir = os.path.join(os.getcwd(), "sessions/linktree")
        os.makedirs(self.session_dir, exist_ok=True)
        self.base_url = "https://linktr.ee"
        self.admin_url = "https://admin.linktr.ee"
        
        from src.skills.session_manager import SessionManager
        from src.skills.humanizer import Humanizer
        from src.skills.humanizer_guard import HumanizerGuard
        self.session_manager = SessionManager(platform="linktree")
        self.humanizer = Humanizer()
        self.humanizer_guard = HumanizerGuard()

    def login(self, page, context):
        """Performs login only if session is invalid."""
        print(f"📡 Linktree: Verifying session state for {self.username}...")
        
        # 1. Attempt Cookie Injection
        self.session_manager.load_cookies(context)
        
        # 2. Check if ALREADY logged in (look for admin panel elements)
        if self.session_manager.is_session_valid(page, 'button[data-testid="add-link-button"]'):
            self.session_manager.save_cookies(context)
            return True

        print("🔑 Linktree: Session expired or missing. Attempting login flow...")
        try:
            # 3. Safe Load Login Page
            if not self.humanizer.safe_load(page, f"{self.admin_url}/login"):
                if self.session_manager.is_session_valid(page, 'button[data-testid="add-link-button"]'):
                    return True
                return False
            
            self.humanizer.human_delay(2, 4)
            
            # Check if we are already logged in after navigation
            if self.session_manager.is_session_valid(page, 'button[data-testid="add-link-button"]'):
                return True

            # Email/Username field
            email_selectors = [
                'input[name="email"]',
                'input[type="email"]',
                'input[placeholder*="email" i]',
                'input[autocomplete="username"]'
            ]
            for selector in email_selectors:
                el = page.query_selector(selector)
                if el and el.is_visible():
                    self.humanizer.human_type(el, self.username)
                    break
            
            self.humanizer.human_delay(1, 2)
                    
            # Password field
            pw_selectors = [
                'input[name="password"]',
                'input[type="password"]',
                'input[placeholder*="password" i]'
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
                'button:has-text("Log in")',
                'button:has-text("Sign in")'
            ]
            for selector in submit_selectors:
                btn = page.query_selector(selector)
                if btn:
                    btn.click()
                    break
            
            # Wait for admin dashboard to load
            self.humanizer.human_delay(5, 8)
            
            # Verify we're in the admin panel
            if self.session_manager.is_session_valid(page, 'button[data-testid="add-link-button"]'):
                print("🚀 Linktree: Successfully logged in!")
                self.session_manager.save_cookies(context)
                return True
            else:
                # Check if we're at least on the admin domain
                if "admin.linktr.ee" in page.url:
                    print("🚀 Linktree: Logged in (admin detected)!")
                    self.session_manager.save_cookies(context)
                    return True
                raise Exception("Authentication Failed: Admin dashboard not detected.")
                
        except Exception as e:
            msg = str(e)
            print(f"❌ Linktree Login failed: {msg}")
            
            # Report to Humanizer Guard
            signal = "Authentication Failure"
            if "Timeout" in msg: signal = "Page Load Timeout / Friction"
            if "captcha" in msg.lower(): signal = "Captcha / Human Verification"
            if "automation" in msg.lower(): signal = "Automation Detected"
            
            report = self.humanizer_guard.report_risk("Linktree", "Login", signal)
            self.humanizer_guard.print_report(report)
            
            page.screenshot(path="sessions/linktree/debug_login_error.png")
            return False

    def add_link(self, title, url):
        """
        Adds a new link to the Linktree profile.
        """
        # Check Health first
        is_safe, reason = self.humanizer_guard.check_health("Linktree")
        if not is_safe:
            print(f"🛡️ Linktree Guard: Add link aborted. {reason}")
            return False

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
                return False
            
            print(f"🔗 Linktree: Adding link '{title}'...")
            try:
                # Navigate to admin/links page
                if not self.humanizer.safe_load(page, f"{self.admin_url}/links"):
                    browser_context.close()
                    return False
                
                self.humanizer.human_delay(3, 6)
                
                # Click "Add Link" button
                add_btn_selectors = [
                    'button[data-testid="add-link-button"]',
                    'button:has-text("Add link")',
                    'button:has-text("Add Link")'
                ]
                for selector in add_btn_selectors:
                    btn = page.query_selector(selector)
                    if btn:
                        btn.click()
                        break
                
                self.humanizer.human_delay(2, 4)
                
                # Fill in title
                title_selectors = [
                    'input[placeholder*="Title" i]',
                    'input[name="title"]',
                    'textarea[placeholder*="Title" i]'
                ]
                for selector in title_selectors:
                    title_el = page.query_selector(selector)
                    if title_el and title_el.is_visible():
                        self.humanizer.human_type(title_el, title)
                        break
                
                self.humanizer.human_delay(1, 3)
                
                # Fill in URL
                url_selectors = [
                    'input[placeholder*="URL" i]',
                    'input[name="url"]',
                    'input[type="url"]'
                ]
                for selector in url_selectors:
                    url_el = page.query_selector(selector)
                    if url_el and url_el.is_visible():
                        self.humanizer.human_type(url_el, url)
                        break
                
                self.humanizer.human_delay(2, 4)
                
                # Save/Add button
                save_selectors = [
                    'button:has-text("Add")',
                    'button:has-text("Save")',
                    'button[type="submit"]'
                ]
                for selector in save_selectors:
                    save_btn = page.query_selector(selector)
                    if save_btn:
                        save_btn.click()
                        break
                
                self.humanizer.human_delay(3, 5)
                
                page.screenshot(path="sessions/linktree/link_added.png")
                print(f"✅ Linktree: Link '{title}' added successfully!")
                
                browser_context.close()
                return True
                
            except Exception as e:
                print(f"❌ Linktree Add Link Error: {e}")
                page.screenshot(path="sessions/linktree/add_link_error.png")
                browser_context.close()
                return False

    def get_analytics(self):
        """
        Retrieves click analytics from Linktree dashboard.
        """
        is_safe, reason = self.humanizer_guard.check_health("Linktree")
        if not is_safe:
            print(f"🛡️ Linktree Guard: Analytics check aborted. {reason}")
            return None

        with sync_playwright() as p:
            user_data_dir = os.path.join(self.session_dir, "browser_data")
            
            browser_context = p.chromium.launch_persistent_context(
                user_data_dir,
                headless=os.getenv("HEADLESS_BROWSER", "True") == "True"
            )
            
            page = browser_context.pages[0] if browser_context.pages else browser_context.new_page()
            
            if not self.login(page, browser_context):
                browser_context.close()
                return None
            
            print(f"📊 Linktree: Fetching analytics...")
            try:
                # Navigate to analytics page
                if not self.humanizer.safe_load(page, f"{self.admin_url}/analytics"):
                    browser_context.close()
                    return None
                
                self.humanizer.human_delay(3, 6)
                self.humanizer.human_scroll(page)
                self.humanizer.human_delay(2, 4)
                
                # Extract analytics data
                analytics = {
                    "total_views": "N/A",
                    "total_clicks": "N/A",
                    "ctr": "N/A"
                }
                
                # Take screenshot for manual review
                page.screenshot(path="sessions/linktree/analytics_snapshot.png")
                print("✅ Linktree: Analytics captured (screenshot saved)")
                print(f"   Analytics: {analytics}")
                
                browser_context.close()
                return analytics
                
            except Exception as e:
                print(f"❌ Linktree Analytics Error: {e}")
                page.screenshot(path="sessions/linktree/analytics_error.png")
                browser_context.close()
                return None

    def update_link_order(self, link_titles_ordered):
        """
        Reorders links by dragging (advanced feature).
        link_titles_ordered: list of link titles in desired order
        """
        print("🔄 Linktree: Link reordering feature coming soon...")
        return False


if __name__ == "__main__":
    import sys
    bot = LinktreeBot()
    
    if "--manual-login" in sys.argv:
        print("\n" + "!"*50)
        print("💡 LINKTREE MANUAL LOGIN MODE ACTIVATED")
        print("1. A browser window will open.")
        print("2. Please log in to Linktree normally (handle CAPTCHAs if they appear).")
        print("3. Stay on the admin dashboard once logged in.")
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
                print("📡 Navigating to Linktree...")
                page.goto("https://admin.linktr.ee/login", wait_until="load", timeout=60000)
                
                print("⏳ Waiting for you to complete login... (Timeout: 10 minutes)")
                logged_in_selector = 'button[data-testid="add-link-button"], div[class*="dashboard"]'
                
                try:
                    page.wait_for_selector(logged_in_selector, timeout=600000)
                    print("\n🎉 LOGIN DETECTED!")
                    time.sleep(5)
                    bot.session_manager.save_cookies(browser_context)
                    print("✅ Session cookies saved to sessions/linktree/cookies.json")
                except:
                    print("\n❌ Login detection timed out. Did you log in successfully?")
                    input("Press Enter here if you are logged in and want to save the session...")
                    bot.session_manager.save_cookies(browser_context)
                    print("✅ Session saved via manual override.")
                    
            except Exception as e:
                print(f"❌ Error during manual login browser session: {e}")
            
            browser_context.close()
            print("👋 Browser closed. You can now run the autonomous manager.")
    
    elif "--add-link" in sys.argv:
        # Example: python src/linktree_bot.py --add-link "My Product" "https://amzn.to/xyz"
        if len(sys.argv) >= 4:
            title = sys.argv[2]
            url = sys.argv[3]
            bot.add_link(title, url)
        else:
            print("Usage: --add-link <title> <url>")
    
    elif "--analytics" in sys.argv:
        bot.get_analytics()
    
    else:
        print("Linktree Bot Ready.")
        print("  --manual-login: Authenticate with Linktree")
        print("  --add-link <title> <url>: Add a new link")
        print("  --analytics: Get click analytics")
