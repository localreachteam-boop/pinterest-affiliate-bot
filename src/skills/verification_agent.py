import json
import os
import requests

class VerificationAgent:
    """
    Skill 6: Distribution Verification ✅
    Verifies if content actually reached the platform.
    """
    def __init__(self, humanizer=None):
        from src.skills.humanizer import Humanizer
        self.humanizer = humanizer or Humanizer()

    def verify_pin_on_profile(self, username, title_keyword):
        """
        Skill: Survival Verification 🔎
        Uses Playwright to check the user's /_created/ tab anonymously.
        Checks if the Pin is visible to the public or if it's been ghosted.
        """
        from playwright.sync_api import sync_playwright
        print(f"📡 Verification: Scoping profile for '{title_keyword}' visibility...")
        
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                
                # We check the /_created/ tab which shows live Pins in chronological order
                profile_url = f"https://www.pinterest.com/{username}/_created/"
                if not self.humanizer.safe_load(page, profile_url):
                    browser.close()
                    return False

                self.humanizer.human_delay(3, 5)
                
                # Check for the keyword in the page content or specific Pin titles
                # Pinterest often lazy-loads, so we'll look for text patterns
                content = page.content().lower()
                keyword = title_keyword.lower()
                
                # We check if the keyword exists at all in the Pin grid
                if keyword in content:
                    print(f"🟢 Verification SUCCESS: Pin '{title_keyword}' is LIVE and visible.")
                    browser.close()
                    return True
                else:
                    print(f"🔴 Verification FAILURE: Pin '{title_keyword}' not found on profile. Possible GHOSTING.")
                    browser.close()
                    return False
            except Exception as e:
                print(f"⚠️ Verification Error: {e}")
                if 'browser' in locals(): browser.close()
                return False

    def verify_link_redirection(self, short_url, expected_domain="amazon.com"):
        """Verifies if the shortened link redirects to the correct destination."""
        print(f"✅ Verification: Testing link redirection for {short_url}...")
        try:
            response = requests.get(short_url, allow_redirects=True, timeout=10)
            if expected_domain in response.url:
                print(f"🟢 Redirection SUCCESS: Link leads to {expected_domain}")
                return True
            else:
                print(f"🔴 Redirection FAILURE: Link leads to {response.url}")
                return False
        except Exception as e:
            print(f"🔴 Redirection ERROR: {e}")
            return False

if __name__ == "__main__":
    va = VerificationAgent()
    va.verify_link_redirection("https://tinyurl.com/yvow5sxs")
