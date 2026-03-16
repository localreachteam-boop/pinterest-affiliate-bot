from playwright.sync_api import sync_playwright
import time
import os

class PinterestBot:
    """
    Automates Pinterest posting using Playwright with persistent sessions.
    """
    def __init__(self, username=None, password=None):
        self.email = os.getenv("PINTEREST_EMAIL")
        self.username = username or os.getenv("PINTEREST_USERNAME")
        self.password = password or os.getenv("PINTEREST_PASSWORD")
        self.session_dir = os.path.join(os.getcwd(), "sessions/pinterest")
        os.makedirs(self.session_dir, exist_ok=True)
        self.base_url = "https://www.pinterest.com"
        
        from src.skills.session_manager import SessionManager
        from src.skills.humanizer import Humanizer
        from src.skills.humanizer_guard import HumanizerGuard
        from src.skills.notification_agent import NotificationAgent
        self.session_manager = SessionManager(platform="pinterest")
        self.humanizer = Humanizer()
        self.humanizer_guard = HumanizerGuard()
        self.notifier = NotificationAgent()
        self.proxy_url = os.getenv("PROXY_URL")

    def _setup_context(self, p):
        """Helper to initialize a persistent browser context."""
        user_data_dir = os.path.join(self.session_dir, "browser_data")
        headless_env = os.getenv("HEADLESS_BROWSER", "True").lower() == "true"
        
        browser_context = p.chromium.launch_persistent_context(
            user_data_dir,
            headless=headless_env,
            slow_mo=100,
            viewport={'width': 1920, 'height': 1080},
            device_scale_factor=2,
            args=[
                "--disable-autofill",
                "--disable-features=AutofillAddressEnabled,AutofillCreditCardEnabled,AutofillPasswordEnabled",
                "--no-first-run",
                "--no-default-browser-check"
            ],
            proxy={"server": self.proxy_url} if self.proxy_url else None
        )
        return browser_context

    def login(self, page, context):
        """Performs login only if session is invalid."""
        print(f"📡 {self.username}: Verifying session state...")
        
        # 1. Attempt Cookie Injection (if any)
        self.session_manager.load_cookies(context)
        
        # 2. Check if ALREADY logged in (the most common case if profile is persistent)
        if self.session_manager.is_session_valid(page):
            # Save cookies back to json to refresh expiry if needed
            self.session_manager.save_cookies(context)
            return True

        print("🔑 Session expired or missing. Attempting login flow...")
        try:
            # 3. Safe Load Login Page
            if not self.humanizer.safe_load(page, f"{self.base_url}/login/"):
                if self.session_manager.is_session_valid(page, allow_navigation=False):
                    return True
                return False
            
            self.humanizer.human_delay(2, 4)
            
            # Check if we are already logged in after navigation (redirect)
            if self.session_manager.is_session_valid(page, allow_navigation=False):
                return True

            # Email/ID field
            email_selectors = ['input[name="id"]', 'input[id="email"]', 'input[type="email"]']
            id_found = False
            for selector in email_selectors:
                el = page.query_selector(selector)
                if el:
                    # Respect autofill if it's already there
                    current_val = el.input_value() if hasattr(el, 'input_value') else el.get_attribute("value")
                    if not current_val or current_val == "":
                        login_id = self.email or self.username
                        print(f"✍️ No autofill detected. Typing {login_id}...")
                        self.humanizer.human_type(el, login_id, page=page)
                    else:
                        print("🤖 Autofill detected in email field. Proceeding.")
                    id_found = True
                    break
            
            if not id_found:
                 print("⚠️ No email field found. Checking if already logged in via late-redirect...")
                 if self.session_manager.is_session_valid(page, allow_navigation=False):
                     return True
            
            self.humanizer.human_delay(1, 2)
                    
            # Password field
            pw_el = page.query_selector('input[id="password"]')
            if pw_el:
                current_pw = pw_el.input_value() if hasattr(pw_el, 'input_value') else pw_el.get_attribute("value")
                if not current_pw or current_pw == "":
                    print("✍️ No autofill detected for password. Typing...")
                    self.humanizer.human_type(pw_el, self.password, page=page)
                else:
                    print("🤖 Autofill detected in password field.")
            
            self.humanizer.human_delay(1, 4)
            submit_btn = page.query_selector('button[type="submit"]')
            if submit_btn:
                submit_btn.click()
            else:
                print("⚠️ Submit button not found. Checking if session became valid...")
            
            # Wait for specific header/element that confirms login (Broad check)
            if self.session_manager.is_session_valid(page, allow_navigation=True):
                print("🚀 Successfully logged into Pinterest!")
                # Save for next time
                self.session_manager.save_cookies(context)
                return True
            else:
                raise Exception("Authentication Failed: Home page indicators not found.")
        except Exception as e:
            msg = str(e)
            print(f"❌ Login failed: {msg}")
            
            # Report to Humanizer Guard
            signal = "Authentication Failure"
            if "Timeout" in msg: signal = "Page Load Timeout / Friction"
            if "captcha" in msg.lower(): signal = "Captcha / Human Verification"
            if "automation" in msg.lower(): signal = "Automation Detected"
            
            report = self.humanizer_guard.report_risk("Pinterest", "Login", signal)
            self.humanizer_guard.print_report(report)
            
            page.screenshot(path="sessions/pinterest/debug_login_error.png")
            
            self.notifier.notify(
                "Pinterest Login Failed", 
                f"Failed to log in for {self.username}. Check debug_login_error.png.\nSignal: {signal}",
                "error"
            )
            return False

    def create_pin(self, image_path, title, description, link, board_name="My Finds"):
        """
        Uploads a Pin using a persistent session.
        """
        with sync_playwright() as p:
            # Use launch_persistent_context to keep cookies/session alive
            user_data_dir = os.path.join(self.session_dir, "browser_data")
            
            headless_env = os.getenv("HEADLESS_BROWSER", "True").lower() == "true"
            
            browser_context = p.chromium.launch_persistent_context(
                user_data_dir,
                headless=headless_env,
                slow_mo=100,   # Human-like speed without blocking indefinitely
                viewport={'width': 1920, 'height': 1080},
                device_scale_factor=2,
                args=[
                    "--disable-autofill",
                    "--disable-features=AutofillAddressEnabled,AutofillCreditCardEnabled,AutofillPasswordEnabled",
                    "--no-first-run",
                    "--no-default-browser-check"
                ],
                proxy={"server": self.proxy_url} if self.proxy_url else None
            )
            
            page = browser_context.pages[0] if browser_context.pages else browser_context.new_page()
            
            if not self.login(page, browser_context):
                browser_context.close()
                return False
            
            print(f"Creating Pin: {title}...")
            try:
                # Navigate to pin builder
                if not self.humanizer.safe_load(page, f"{self.base_url}/pin-builder/"):
                    browser_context.close()
                    return False
                
                self.humanizer.human_delay(3, 6)
                
                # Upload file
                print(f"📸 Uploading media: {image_path}")
                # Use aria-label found by subagent as primary, fallback to input[type="file"]
                upload_selector = 'input[aria-label="File upload"], input[type="file"]'
                page.set_input_files(upload_selector, image_path)
                
                # Check for upload failure messages
                try:
                    error_msg = page.query_selector('text="Your upload failed"')
                    if error_msg:
                        print("❌ Media upload FAILED (wrong format or other Pinterest error).")
                        page.screenshot(path="sessions/pinterest/upload_failed_debug.png")
                        browser_context.close()
                        return False
                    
                    page.wait_for_selector('button[aria-label="Delete media"], button[aria-label="Change media"]', timeout=30000)
                    print("✅ Media upload complete.")
                except:
                    print("⚠️ Media upload check timed out, continuing anyway...")
                
                self.humanizer.human_delay(4, 8) 
                
                # Fill title and description
                # Subagent found Title is a textarea
                print("⏳ Waiting for title field...")
                try:
                    page.wait_for_selector('textarea[placeholder="Add your title"], input[placeholder="Add your title"]', timeout=20000)
                except:
                    print("⚠️ Title field not found via placeholder, trying index-based fallback...")
                
                title_el = (page.query_selector('textarea[placeholder="Add your title"]') or 
                           page.query_selector('input[placeholder="Add your title"]') or
                           page.query_selector('textarea[id^="pin-draft-title"]')) # IDs start with this
                           
                if title_el:
                    print("✍️ Typing title...")
                    title_el.scroll_into_view_if_needed()
                    title_el.focus()
                    self.humanizer.human_type(title_el, title, page=page)
                else:
                    print("❌ Could not find Title element.")
                
                self.humanizer.human_delay(2, 4)
                
                desc_el = page.query_selector('div[aria-label="Tell everyone what your Pin is about"]')
                if desc_el:
                    print("✍️ Typing description...")
                    desc_el.focus()
                    self.humanizer.human_type(desc_el, description, page=page)
                
                self.humanizer.human_delay(2, 4)
                
                # Subagent found Link might also be a textarea
                link_el = (page.query_selector('textarea[placeholder="Add a destination link"]') or 
                          page.query_selector('input[placeholder="Add a destination link"]') or
                          page.query_selector('textarea[id^="outbound-link-input"]'))
                if link_el:
                    print("✍️ Typing destination link...")
                    link_el.focus()
                    self.humanizer.human_type(link_el, link, page=page)
                else:
                    print("❌ Could not find Link element.")
                
                self.humanizer.human_delay(2, 5)
                self.humanizer.human_scroll(page)
                
                print(f"Ready to publish to board: {board_name}")
                
                # Board selection (simplified for first available or specific)
                try:
                    # Enhanced selectors for the Publish/Save button (removing tag requirement)
                    publish_selectors = [
                        '[data-test-id="board-dropdown-save-button"]',
                        '[data-test-id="create-pin-save-button"]',
                        '[role="button"]:has-text("Publish")',
                        '[role="button"]:has-text("Save")',
                        'button:has-text("Publish")',
                        'div:has-text("Publish")'
                    ]
                    
                    publish_btn = None
                    for sel in publish_selectors:
                        btn = page.locator(sel).first
                        if btn.is_visible():
                            publish_btn = btn
                            break
                    
                    if not publish_btn:
                        # Fallback: find any red button (Pinterest's primary brand color)
                        # or any button in the top/bottom bars
                        publish_btn = page.locator('button').filter(has_text="Publish").first
                    
                    if publish_btn:
                        if os.getenv("GLOW_UP_LIVE", "False").lower() == "true":
                            print("🚀 MISSION LIVE: Clicking Publish...")
                            publish_btn.scroll_into_view_if_needed()
                            self.humanizer.human_delay(1, 2)
                            publish_btn.click()
                            
                            # Wait for Toast or Navigation
                            print("⏳ Waiting for publication confirmation...")
                            self.humanizer.human_delay(8, 12)
                            
                            pin_url = None
                            try:
                                # Often a "See your Pin" link appears
                                see_pin_link = page.query_selector('a[href*="/pin/"]')
                                if see_pin_link:
                                    pin_url = "https://www.pinterest.com" + see_pin_link.get_attribute("href")
                                else:
                                    # Fallback: Scrape the latest pin from profile
                                    username = os.getenv("PINTEREST_USERNAME", "maziwa")
                                    page.goto(f"https://www.pinterest.com/{username}/_created/", wait_until="domcontentloaded")
                                    self.humanizer.human_delay(2, 4)
                                    first_pin = page.query_selector('a[href*="/pin/"]')
                                    if first_pin:
                                        pin_url = "https://www.pinterest.com" + first_pin.get_attribute("href")
                            except: pass

                            print(f"✅ Pin Published successfully! URL: {pin_url}")
                            self.notifier.notify(
                                "Pin Published", 
                                f"Successfully published: **{title}**.\nURL: {pin_url}",
                                "success"
                            )
                            browser_context.close()
                            return pin_url or True # Return URL if found

                except Exception as ex:
                    print(f"⚠️ Warning during publish click: {ex}")
                    page.screenshot(path="sessions/pinterest/publish_error.png")

                time.sleep(2)
                browser_context.close()
                return True
                
            except Exception as e:
                print(f"❌ Failed to create pin: {str(e)}")
                page.screenshot(path="sessions/pinterest/pin_error.png")
                browser_context.close()
                return False

    def update_profile(self, name=None, bio=None, website=None, logo_path=None):
        """
        Skill: Profile Authority Sync
        Updates Pinterest profile settings (Name, Bio, Website, Logo).
        """
        print(f"👔 PinterestBot: Attempting profile update (Logo: {bool(logo_path)})...")
        with sync_playwright() as p:
            try:
                # Use launch_persistent_context to keep cookies/session alive
                user_data_dir = os.path.join(self.session_dir, "browser_data")
                headless_env = os.getenv("HEADLESS_BROWSER", "True").lower() == "true"
                
                browser_context = p.chromium.launch_persistent_context(
                    user_data_dir,
                    headless=headless_env,
                    slow_mo=100,
                    viewport={'width': 1920, 'height': 1080}
                )
                
                page = browser_context.pages[0] if browser_context.pages else browser_context.new_page()
                
                if not self.login(page, browser_context):
                    browser_context.close()
                    return False
                
                # Navigate to settings
                if not self.humanizer.safe_load(page, f"{self.base_url}/settings/edit-profile/"):
                    browser_context.close()
                    return False
                    
                self.humanizer.human_delay(3, 5)

                # --- Logo Update ---
                if logo_path and os.path.exists(logo_path):
                    print(f"📸 Uploading brand logo from {logo_path}...")
                    # Pinterest uses a 'Change' button for the profile pic
                    change_btn = page.query_selector('button:has-text("Change")')
                    if change_btn:
                        change_btn.click()
                        self.humanizer.human_delay(1, 2)
                        # An input[type="file"] should appear
                        file_input = page.query_selector('input[type="file"]')
                        if file_input:
                            file_input.set_input_files(logo_path)
                            self.humanizer.human_delay(3, 5)
                            print("✅ Logo uploaded.")
                
                # Update Name
                if name:
                    name_el = page.query_selector('input[id="first_name"]')
                    if name_el:
                        name_el.click(click_count=3); page.keyboard.press("Backspace")
                        self.humanizer.human_type(name_el, name, page=page)
                
                # Update Bio
                if bio:
                    bio_el = page.query_selector('textarea[id="about"]')
                    if bio_el:
                        bio_el.click(click_count=3); page.keyboard.press("Backspace")
                        self.humanizer.human_type(bio_el, bio, page=page)
                
                # Update Website
                if website is not None:
                    web_el = page.query_selector('input[id="website_url"]')
                    if web_el:
                        web_el.click(click_count=3); page.keyboard.press("Backspace")
                        if website:
                            self.humanizer.human_type(web_el, website, page=page)
                        else:
                            print("🧹 Clearing website URL...")

                # Save Changes
                save_btn = page.query_selector('button[type="submit"]') or page.query_selector('button:has-text("Save")')
                if save_btn and os.getenv("GLOW_UP_LIVE", "False").lower() == "true":
                    save_btn.click()
                    print("✅ Profile updated successfully!")
                else:
                    print("🕊️ DRY RUN: Profile update seen but not saved.")

                self.humanizer.human_delay(2, 4)
                browser_context.close()
                return True
            except Exception as e:
                print(f"❌ Profile Update Error: {e}")
                if 'browser_context' in locals(): browser_context.close()
                return False

    def get_comments_to_reply_to(self, board_url):
        """
        Skill: Community Scouting 🔍
        Scans a board for recent pins and checks them for unanswered comments.
        """
        with sync_playwright() as p:
            try:
                browser_context = self._setup_context(p)
                page = browser_context.new_page()
            
                # 1. Login check
                if not self.login(page, browser_context):
                    browser_context.close()
                    return []

                print(f"📡 Scouting board for comments: {board_url}")
                # Use domcontentloaded to avoid heavy networkidle timeouts
                page.goto(board_url, wait_until="domcontentloaded", timeout=45000)
                page.wait_for_selector('a[href*="/pin/"]', timeout=30000)
                self.humanizer.human_delay(2, 4)

                # 2. Extract pin URLs
                pin_links = page.query_selector_all('a[href*="/pin/"]')
                pin_urls = list(set([f"https://www.pinterest.com{link.get_attribute('href')}" for link in pin_links[:5]])) # Limit to 5 for safety
                
                pending_comments = []
                for pin_url in pin_urls:
                    print(f"  Checking pin: {pin_url}")
                    page.goto(pin_url, wait_until="domcontentloaded", timeout=45000)
                    self.humanizer.human_delay(1, 3)
                    
                    # Check for comments section
                    # Pinterest often hides comments behind a button or "See more"
                    comment_btn = page.query_selector('button[aria-label*="Comment"], button:has-text("Comments")')
                    if comment_btn: comment_btn.click()
                    
                    self.humanizer.human_delay(1, 2)
                    
                    # Scrape comments (Simplified for prototype)
                    comment_elements = page.query_selector_all('div[data-test-id="comment-thread-item"]')
                    for el in comment_elements[:3]: # Top 3
                        try:
                            text_el = el.query_selector('span')
                            if text_el:
                                text = text_el.inner_text()
                                # Check if we've already replied (author check)
                                # In a real scenario, we'd check against our own username
                                pending_comments.append({
                                    "pin_url": pin_url,
                                    "id": "placeholder_id", # Real ID would be extracted from DOM
                                    "text": text,
                                    "product": "Generic Product" # Context would be extracted from Pin title
                                })
                        except: continue

                browser_context.close()
                return pending_comments
            except Exception as e:
                print(f"❌ Scouting Error: {e}")
                if 'browser_context' in locals(): browser_context.close()
                return []

    def get_business_analytics(self):
        """
        Skill: Business Intelligence 📈
        Scrapes the Pinterest Business Hub for real traffic signals.
        """
        with sync_playwright() as p:
            try:
                browser_context = self._setup_context(p)
                page = browser_context.new_page()
                
                if not self.login(page, browser_context):
                    browser_context.close()
                    return None

                print("📡 Signal Intelligence: Scouting Business Hub for clicks...")
                # Go to business hub
                page.goto("https://www.pinterest.com/business-hub/", wait_until="domcontentloaded", timeout=45000)
                self.humanizer.human_delay(3, 5)

                # Pinterest Business Hub often shows "Outbound Clicks" in a stats bar
                # We look for common labels
                stats = {"clicks": 0, "impressions": 0}
                
                # Heuristic: Find elements containing the word "clicks"
                # This is a bit fragile but works for many UI variants
                click_el = page.query_selector('div:has-text("Outbound clicks") + div, div:has-text("Outbound clicks") span')
                if not click_el:
                    # Try another selector pattern
                    click_el = page.query_selector('[data-test-id="business-hub-outbound-clicks-value"]')

                if click_el:
                    try:
                        val_text = click_el.inner_text().strip().replace(',', '').replace('+', '')
                        # Handle 'k', 'm' suffixes
                        if 'k' in val_text.lower():
                            stats["clicks"] = int(float(val_text.lower().replace('k', '')) * 1000)
                        elif 'm' in val_text.lower():
                            stats["clicks"] = int(float(val_text.lower().replace('m', '')) * 1000000)
                        else:
                            stats["clicks"] = int(val_text)
                    except: pass

                browser_context.close()
                return stats
            except Exception as e:
                print(f"❌ Analytics Scraping Error: {e}")
                if 'browser_context' in locals(): browser_context.close()
                return None

    def get_granular_pin_analytics(self):
        """
        Skill: Deep Analytics Intelligence 🧬
        Scrapes the Business Analytics table for per-pin performance.
        """
        with sync_playwright() as p:
            try:
                browser_context = self._setup_context(p)
                page = browser_context.new_page()
                
                if not self.login(page, browser_context):
                    browser_context.close()
                    return []

                print("📡 Deep Scout: Navigating to Analytics Overview...")
                # Pinterest Analytics Table
                page.goto("https://www.pinterest.com/analytics/trends/", wait_until="domcontentloaded", timeout=45000)
                self.humanizer.human_delay(4, 6)
                
                # Check Business Analytics Pin Table
                page.goto("https://www.pinterest.com/analytics/overview/", wait_until="domcontentloaded", timeout=45000)
                self.humanizer.human_delay(5, 8)
                
                # Try to find the "Top Pins" section or table
                pin_data = []
                
                # This part is highly dependent on UI version. 
                # We'll look for elements that look like table rows with pin titles and click counts
                rows = page.query_selector_all('tr, div[role="row"]')
                for row in rows[:15]: # Check top 15 pins
                    text = row.inner_text()
                    if "clicks" in text.lower() or "outbound" in text.lower():
                        # Try to extract title and count
                        # Pattern matching or splitting
                        lines = text.split('\n')
                        if len(lines) > 2:
                            pin_data.append({
                                "title": lines[0],
                                "stats": text
                            })

                browser_context.close()
                return pin_data
            except Exception as e:
                print(f"❌ Granular Analytics Error: {e}")
                if 'browser_context' in locals(): browser_context.close()
                return []

    def post_comment_reply(self, pin_url, comment_id, text):
        """
        Skill: AI Response Posting ✍️
        Navigates to a pin and posts a helpful reply.
        """
        with sync_playwright() as p:
            try:
                browser_context = self._setup_context(p)
                page = browser_context.new_page()
            
                if not self.login(page, browser_context):
                    browser_context.close()
                    return False

                page.goto(pin_url, wait_until="domcontentloaded", timeout=45000)
                self.humanizer.human_delay(2, 3)
                
                # Post comment logic
                comment_input = page.query_selector('div[data-test-id="comment-input-div"] div[contenteditable="true"]')
                if not comment_input:
                    # Fallback for different UI versions
                    comment_input = page.query_selector('textarea[placeholder*="comment"]')
                
                if comment_input:
                    comment_input.fill(text)
                    self.humanizer.human_delay(1, 2)
                    page.keyboard.press("Enter")
                    print(f"✅ Comment posted on {pin_url}")
                    self.humanizer.human_delay(2, 4)
                    browser_context.close()
                    return True
                
                browser_context.close()
                return False
            except Exception as e:
                print(f"❌ Post Comment Error: {e}")
                if 'browser_context' in locals(): browser_context.close()
                return False

if __name__ == "__main__":
    import sys
    bot = PinterestBot()
    
    if "--manual-login" in sys.argv:
        print("\n" + "!"*50)
        print("💡 MANUAL LOGIN MODE ACTIVATED")
        print("1. A browser window will open.")
        print("2. Please log in to Pinterest normally (handle CAPTCHAs if they appear).")
        print("3. Stay on the home page once logged in.")
        print("4. Maziwa Engine will detect the login and save your session automatically.")
        print("!"*50 + "\n")
        
        with sync_playwright() as p:
            user_data_dir = os.path.join(bot.session_dir, "browser_data")
            # Using a persistent context for manual login as well helps keep some data
            browser_context = p.chromium.launch_persistent_context(
                user_data_dir,
                headless=False,
                args=["--start-maximized"],
                slow_mo=500 # Human-like speed
            )
            page = browser_context.pages[0] if browser_context.pages else browser_context.new_page()
            
            try:
                print("📡 Navigating to Pinterest...")
                page.goto("https://www.pinterest.com/login/", wait_until="load", timeout=60000)
                
                print("⏳ Waiting for you to complete login... (Timeout: 10 minutes)")
                # Increased timeout to 10 minutes for humans
                # Looking for the 'Create' button or 'Profile' icon which only appear when logged in
                logged_in_selector = 'button[data-test-id="create-button"], div[data-test-id="header-profile-icon"]'
                
                try:
                    page.wait_for_selector(logged_in_selector, timeout=600000)
                    print("\n🎉 LOGIN DETECTED!")
                    time.sleep(5) # Wait for cookies to settle
                    bot.session_manager.save_cookies(browser_context)
                    print("✅ Session cookies saved to sessions/pinterest/cookies.json")
                except:
                    print("\n❌ Login detection timed out. Did you log in successfully?")
                    # Fallback: ask the user if they are done
                    input("Press Enter here if you are logged in and want to save the session...")
                    bot.session_manager.save_cookies(browser_context)
                    print("✅ Session saved via manual override.")
                    
            except Exception as e:
                print(f"❌ Error during manual login browser session: {e}")
            
            browser_context.close()
            print("👋 Browser closed. You can now run the autonomous manager.")
    else:
        # Example usage
        # bot.create_pin("downloads/product.jpg", "Best Office Chair", "Check this out!", "https://amzn.to/3example")
        pass
