from playwright.sync_api import sync_playwright
import sys

def check_amazon(url):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        print(f"Loading {url}...")
        page.goto(url, wait_until="networkidle")
        
        # Take a screenshot to see what's wrong (CAPTCHA?)
        page.screenshot(path="amazon_check.png")
        print("Screenshot saved to amazon_check.png")
        
        with open("amazon_check.html", "w") as f:
            f.write(page.content())
            
        browser.close()

if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "https://www.amazon.com/dp/B0FL9L2CKD/"
    check_amazon(url)
