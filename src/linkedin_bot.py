from playwright.sync_api import sync_playwright
import time
import os

class LinkedInBot:
    """
    Skill: LinkedIn Distribution 💼
    Follows HUMANIZER_GUARD rules for safe affiliate b2b/professional posting.
    """
    def __init__(self, username=None, password=None):
        self.username = username or os.getenv("LINKEDIN_USERNAME")
        self.password = password or os.getenv("LINKEDIN_PASSWORD")
        self.session_dir = os.path.join(os.getcwd(), "sessions/linkedin")
        os.makedirs(self.session_dir, exist_ok=True)
        self.base_url = "https://www.linkedin.com"
        
        from src.skills.session_manager import SessionManager
        from src.skills.humanizer import Humanizer
        from src.skills.humanizer_guard import HumanizerGuard
        self.session_manager = SessionManager(platform="linkedin")
        self.humanizer = Humanizer()
        self.humanizer_guard = HumanizerGuard()

    def login(self, page, context):
        """Performs safe login with session reuse."""
        print(f"📡 LinkedIn: Checking authentication for {self.username}...")
        self.session_manager.load_cookies(context)
        
        # Verify Session (LinkedIn home feed or 'Me' icon)
        if self.session_manager.is_session_valid(page, 'div.feed-identity-module'):
            return True

        try:
            if not self.humanizer.safe_load(page, f"{self.base_url}/login"):
                return False
            
            self.humanizer.human_delay(2, 5)
            
            # Login Form
            page.fill('input#username', self.username)
            self.humanizer.human_delay(1, 2)
            page.fill('input#password', self.password)
            self.humanizer.human_delay(1, 4)
            page.click('button[type="submit"]')
            
            # Check for CAPTCHA or Success
            self.humanizer.human_delay(5, 8)
            if self.session_manager.is_session_valid(page, 'div.feed-identity-module'):
                print("🚀 LinkedIn: Successfully logged in.")
                self.session_manager.save_cookies(context)
                return True
            else:
                raise Exception("LinkedIn Login Failed or CAPTCHA detected")

        except Exception as e:
            print(f"❌ LinkedIn Login Error: {e}")
            report = self.humanizer_guard.report_risk("LinkedIn", "Login", str(e))
            self.humanizer_guard.print_report(report)
            return False

    def post_update(self, text, media_path=None):
        """Creates a post update on LinkedIn."""
        # Check Health first
        is_safe, reason = self.humanizer_guard.check_health("LinkedIn")
        if not is_safe:
            print(f"🛡️ LinkedIn Guard: Post aborted. {reason}")
            return False

        with sync_playwright() as p:
            user_data_dir = os.path.join(self.session_dir, "browser_data")
            browser_context = p.chromium.launch_persistent_context(
                user_data_dir,
                headless=os.getenv("HEADLESS_BROWSER", "True") == "True"
            )
            page = browser_context.pages[0] if browser_context.pages else browser_context.new_page()
            
            if not self.login(page, browser_context):
                browser_context.close()
                return False
            
            print("📝 LinkedIn: Preparing post...")
            try:
                # Click 'Start a post'
                page.click('button.share-mb-launcher')
                self.humanizer.human_delay(2, 4)
                
                # Type content
                editor = page.locator('div[role="textbox"]').first
                self.humanizer.human_type(editor, text)
                self.humanizer.human_delay(2, 5)
                
                # In a real scenario, handle media upload here
                
                # Post
                page.click('button.share-actions__primary-action')
                print("✅ LinkedIn: Post successfully shared!")
                browser_context.close()
                return True
            except Exception as e:
                print(f"❌ LinkedIn Post Error: {e}")
                browser_context.close()
                return False

if __name__ == "__main__":
    # Test stub
    pass
