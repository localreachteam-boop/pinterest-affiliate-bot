from playwright.sync_api import sync_playwright
import os
import json
import time

def save_session():
    email = "local.reachteam@gmail.com"
    password = "Lreachteam@gmail"
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            viewport={'width': 1920, 'height': 1080}
        )
        page = context.new_page()
        
        print(f"Navigating to Pinterest login...")
        page.goto("https://www.pinterest.com/login/", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(5000) # Manual settle time
        
        # Check if already logged in (redirected)
        if "login" not in page.url:
            print(f"Already logged in (Redirected to {page.url})")
        else:
            try:
                print("Entering credentials...")
                page.fill('input[id="email"], input[name="id"]', email)
                page.fill('input[id="password"]', password)
                page.click('button[type="submit"]')
                
                # Wait for any post-login URL
                print("Waiting for authentication...")
                page.wait_for_url("**/pinterest.com/**", timeout=30000)
                time.sleep(5) # Let cookies settle
            except Exception as e:
                print(f"Login interaction failed: {e}")

        # Final check: are we logged in?
        print(f"Current URL: {page.url}")
        content = page.content().lower()
        if "login" not in page.url and ("alula" in content or "profile" in content or "hub" in content):
            print("Login SUCCESS (detected via URL/Content)")
            cookies = context.cookies()
            os.makedirs("sessions/pinterest", exist_ok=True)
            with open("sessions/pinterest/cookies.json", "w") as f:
                json.dump(cookies, f, indent=2)
            print(f"✅ Session saved! ({len(cookies)} cookies captured)")
        else:
            print("❌ Login failed to reach a verified state.")
            page.screenshot(path="login_debug_final.png")
            
        browser.close()

if __name__ == "__main__":
    save_session()
