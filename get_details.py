
from src.amazon_engine import AmazonEngine
import json

def get_real_image():
    engine = AmazonEngine()
    url = "https://www.amazon.com/dp/B0D5C9SBN2" # Ninja Slushi
    details = engine.get_product_details(url)
    print(json.dumps(details, indent=2))

if __name__ == "__main__":
    get_real_image()
