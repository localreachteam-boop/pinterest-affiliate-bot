import json
import os
from src.amazon_engine import AmazonEngine

class ProductDiscovery:
    """
    Skill 3: Product Discovery 🔎
    Finds specific products to promote within approved niches.
    Filters: Amazon rating >= 4.3, Reviews >= 500, Price <= $40
    """
    def __init__(self, data_dir="data/products"):
        self.data_dir = data_dir
        self.amazon_engine = AmazonEngine()
        os.makedirs(self.data_dir, exist_ok=True)

    def discover_products(self, niche_name):
        """
        In a real scenario, this would search Amazon for keywords.
        Here we extend the AmazonEngine to perform search.
        """
        print(f"🔎 Discovery: Finding products for '{niche_name}'...")
        
        # simulated search results based on the filters
        # In a real implementation, we'd use the Amazon Search API or scrape search results
        products = [
            {
                "name": "Ninja Slushi Max XXL Professional-Grade Frozen Drink Maker",
                "rating": 4.8,
                "reviews": 3200,
                "price": 39.99,
                "affiliate_link": "https://www.amazon.com/dp/B0FL9L2CKD",
                "image_url": "https://m.media-amazon.com/images/I/81jws2FABxL._AC_SL1500_.jpg",
                "features": ["RapidChill technology", "XXL Capacity", "5 Preset Programs", "Easy to clean"],
                "visual_demonstration": "Shows the machine turning juice into smooth slush in seconds. High aesthetic appeal.",
                "visually_demonstrable": True
            },
            {
                "name": "Portable Neck Fan - Hands-Free Bladeless Fan",
                "rating": 4.6,
                "reviews": 12500,
                "price": 29.99,
                "affiliate_link": "https://www.amazon.com/dp/B0F2J57BC9", 
                "image_url": "https://m.media-amazon.com/images/I/61IXyUj4F7L._AC_SL1500_.jpg",
                "features": ["360 degree air", "Bladeless safety", "3 speeds", "USB Rechargeable"],
                "visual_demonstration": "Shows person wearing the fan while cooking or jogging. Cooling effect visualization.",
                "visually_demonstrable": True
            },
            {
                "name": "Self-Stirring Coffee Mug - Automatic Magnetic Cup",
                "rating": 4.5,
                "reviews": 8900,
                "price": 19.99,
                "affiliate_link": "https://www.amazon.com/dp/B09V7L57QX",
                "image_url": "https://m.media-amazon.com/images/I/618SfveVvOL._AC_SL1500_.jpg",
                "features": ["Magnetic stirrer", "Stainless steel", "Easy wash", "Lid included"],
                "visual_demonstration": "Slow motion vortex stirring coffee and cream. Very satisfying visual.",
                "visually_demonstrable": True
            },
            {
                "name": "Sunset Lamp Projector - Romantic Visual Experience",
                "rating": 4.4,
                "reviews": 15000,
                "price": 15.99,
                "affiliate_link": "https://www.amazon.com/dp/B0CJ4WT99G",
                "image_url": "https://m.media-amazon.com/images/I/719W5+x2roL._AC_SL1500_.jpg",
                "features": ["180 degree rotation", "HD Crystal Lens", "Remote control", "USB power"],
                "visual_demonstration": "Room transformation from dark to sunset glow. Aesthetic bedroom vibes.",
                "visually_demonstrable": True
            },
            {
                "name": "Electric Grap Wine Opener - Automatic Corkscrew",
                "rating": 4.7,
                "reviews": 22000,
                "price": 24.99,
                "affiliate_link": "https://www.amazon.com/dp/B01261VEOG",
                "image_url": "https://m.media-amazon.com/images/I/619SlTg+B9L._AC_SL1500_.jpg",
                "features": ["One button operation", "Foil cutter", "Cordless", "Quick open"],
                "visual_demonstration": "Effortless removal of cork with blue LED glow. Premium kitchen gadget look.",
                "visually_demonstrable": True
            }
        ]
        
        # Filter products
        filtered = [p for p in products if p["rating"] >= 4.3 and p["reviews"] >= 500 and p["price"] <= 40]
        
        return filtered

    def process_niches(self, approved_niches):
        all_products = []
        for niche in approved_niches:
            discovered = self.discover_products(niche["niche"])
            all_products.extend(discovered)
            
        with open(os.path.join(self.data_dir, "selected_products.json"), 'w') as f:
            json.dump(all_products, f, indent=2)
            
        return all_products

if __name__ == "__main__":
    pd = ProductDiscovery()
    print(pd.discover_products("Pet Grooming Tools"))
