import requests
import json
import os

class LinkShortener:
    """
    Skill: Link Masking / Shortener 🔗
    Protects account health by avoiding raw affiliate links.
    """
    def __init__(self):
        # We can use multiple providers for survival/redundancy
        self.providers = ["tinyurl", "dub.sh"] # Simplified for demo

    def shorten(self, long_url):
        """Shortens a link using TinyURL API (no auth required for basic)."""
        print(f"🔗 Masking link: {long_url[:50]}...")
        try:
            api_url = f"http://tinyurl.com/api-create.php?url={long_url}"
            response = requests.get(api_url, timeout=10)
            if response.status_code == 200:
                short_url = response.text
                print(f"✅ Link Masked: {short_url}")
                return short_url
        except Exception as e:
            print(f"⚠️ Link Masking failed: {e}. Falling back to raw URL.")
            
        return long_url

if __name__ == "__main__":
    ls = LinkShortener()
    print(ls.shorten("https://www.amazon.com/dp/B0DEBUG1?tag=my-affiliate-id"))
