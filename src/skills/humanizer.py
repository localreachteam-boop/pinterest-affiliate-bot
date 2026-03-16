import time
import random
import requests
import os

class Humanizer:
    """
    Skill: Humanizer 🧠
    Handles network stability, adds human-like interactions, and protects against 'page-not-loading' detection.
    """
    def __init__(self):
        self.max_retries = 3

    def wait_for_internet(self):
        """Ensures the network is up before proceeding."""
        print("🌍 Humanizer: Checking network stability...")
        for attempt in range(5):
            try:
                # Use a reliable global endpoint
                requests.get("https://www.google.com", timeout=5)
                return True
            except:
                print(f"⚠️ Network Down. Waiting 10s... (Attempt {attempt+1}/5)")
                time.sleep(10)
        return False

    def human_delay(self, min_sec=1, max_sec=4):
        """Adds a randomized delay to mimic human thinking/interaction."""
        delay = random.uniform(min_sec, max_sec)
        time.sleep(delay)

    def human_type(self, element, text, page=None):
        """Types text slowly like a human, ensuring the field is cleared first."""
        element.focus()
        element.click()
        # Clear existing text
        try:
            element.press("Control+A")
            element.press("Backspace")
        except:
            pass
            
        # Use page keyboard or element directly
        if page:
             for char in text:
                page.keyboard.type(char, delay=random.randint(40, 100))
        else:
            for char in text:
                element.type(char, delay=random.randint(40, 100))

    def human_scroll(self, page):
        """Randomly scrolls to mimic reading behavior."""
        scroll_amount = random.randint(300, 700)
        page.evaluate(f"window.scrollBy(0, {scroll_amount})")
        self.human_delay(1, 2)

    def safe_load(self, page, url, timeout=45000):
        """Attempts to load a page with network failure resilience."""
        print(f"📡 Humanizer: Safely loading {url}...")
        for attempt in range(self.max_retries):
            try:
                # Wait for 'commit' is faster, but we then wait for a specific element
                response = page.goto(url, wait_until="commit", timeout=timeout)
                if response and response.status < 400:
                    print(f"✅ Page loaded on attempt {attempt+1}")
                    return True
                else:
                    print(f"⚠️ Received status {response.status if response else 'None'}. Retrying...")
            except Exception as e:
                print(f"⚠️ Page load failed: {str(e)[:50]}. Retrying...")
                # Check internet before retrying
                self.wait_for_internet()
                time.sleep(random.randint(3, 7))
        
        return False

if __name__ == "__main__":
    h = Humanizer()
    h.wait_for_internet()
