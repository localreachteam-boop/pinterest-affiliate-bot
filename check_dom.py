
from src.pinterest_bot import PinterestBot
from playwright.sync_api import sync_playwright
import os

def check_builder_dom():
    bot = PinterestBot()
    with sync_playwright() as p:
        user_data_dir = os.path.join(bot.session_dir, "browser_data")
        browser_context = p.chromium.launch_persistent_context(
            user_data_dir,
            headless=True,
            viewport={'width': 1280, 'height': 800}
        )
        page = browser_context.pages[0] if browser_context.pages else browser_context.new_page()
        
        if bot.login(page, browser_context):
            print("Logged in, navigating to pin builder...")
            page.goto("https://www.pinterest.com/pin-builder/")
            page.wait_for_timeout(5000) # Wait for load
            
            # Dump the page content to see selectors
            content = page.content()
            with open("builder_dom.html", "w") as f:
                f.write(content)
            
            # Take a screenshot to verify state
            page.screenshot(path="sessions/pinterest/builder_verification.png")
            print("DOM dumped to builder_dom.html and screenshot saved.")
        else:
            print("Login failed.")
        
        browser_context.close()

if __name__ == "__main__":
    check_builder_dom()
