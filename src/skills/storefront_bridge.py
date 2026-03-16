import os
import json
from datetime import datetime

class StorefrontBridge:
    """
    Skill: STOREFRONT_BRIDGE 🏰
    Purpose: Create high-authority intermediate landing pages (Bridge Pages) 
    to protect affiliate links and improve click-to-sale conversion.
    """
    def __init__(self, output_dir="data/bridge"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def generate_bridge(self, product_data):
        """
        Generates a premium, mobile-optimized HTML landing page for a specific product.
        """
        name = product_data.get("name", "Exclusive Find")
        price = product_data.get("price", "Check Price")
        image = product_data.get("image_url", "")
        # Use processed pin if available for better internal visual consistency
        if product_data.get("processed_pin_path"):
            # We need a relative path or a public web path
            # For local demo, we'll try to use the raw image or a placeholder
            image = product_data.get("image_url") 

        link = product_data.get("affiliate_link") or product_data.get("url")
        
        # Premium Modern Aesthetic (Glassmorphism + Outfit Font)
        html_template = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Alula Store | {name}</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg: #f8fafc;
            --card: #ffffff;
            --accent: #6366f1;
            --text: #1e293b;
        }}
        body {{
            background: var(--bg);
            color: var(--text);
            font-family: 'Outfit', sans-serif;
            margin: 0;
            display: flex;
            flex-direction: column;
            align-items: center;
            min-height: 100vh;
            padding: 20px;
        }}
        .bridge-card {{
            background: var(--card);
            max-width: 450px;
            width: 100%;
            border-radius: 30px;
            overflow: hidden;
            box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.1);
            text-align: center;
            margin-top: 40px;
            padding-bottom: 40px;
            border: 1px solid rgba(0,0,0,0.05);
        }}
        .badge {{
            background: #fdf2f2;
            color: #ef4444;
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 0.75rem;
            font-weight: 700;
            display: inline-block;
            margin-top: 20px;
            text-transform: uppercase;
        }}
        .product-img {{
            width: 100%;
            height: 350px;
            object-fit: contain;
            background: #fff;
            padding: 20px;
            box-sizing: border-box;
        }}
        .content {{
            padding: 0 32px;
        }}
        h1 {{
            font-size: 1.5rem;
            font-weight: 800;
            margin: 20px 0 10px 0;
            line-height: 1.2;
        }}
        .price {{
            font-size: 1.25rem;
            color: var(--accent);
            font-weight: 700;
            margin-bottom: 24px;
        }}
        .cta-btn {{
            background: var(--accent);
            color: white;
            padding: 18px 40px;
            border-radius: 16px;
            text-decoration: none;
            font-weight: 700;
            font-size: 1.1rem;
            display: block;
            transition: transform 0.2s cubic-bezier(0.175, 0.885, 0.32, 1.275);
            box-shadow: 0 10px 20px rgba(99, 102, 241, 0.3);
        }}
        .cta-btn:active {{ transform: scale(0.95); }}
        .footer {{
            margin-top: auto;
            color: #94a3b8;
            font-size: 0.8rem;
            padding: 40px 0;
            max-width: 400px;
            text-align: center;
            line-height: 1.5;
        }}
    </style>
</head>
<body>
    <div class="bridge-card">
        <span class="badge">Amazon Best Seller</span>
        <img src="{image}" class="product-img" alt="{name}">
        <div class="content">
            <h1>{name}</h1>
            <div class="price">{price}</div>
            <a href="{link}" class="cta-btn">View Deal on Amazon</a>
        </div>
    </div>
    <div class="footer">
        As an Amazon Associate, I earn from qualifying purchases. This supports our ability to find and share the best viral finds for you.
    </div>
</body>
</html>
        """
        filename = f"bridge_{product_data.get('name').replace(' ', '_')[:20]}.html"
        save_path = os.path.join(self.output_dir, filename)
        
        with open(save_path, 'w') as f:
            f.write(html_template)
            
        print(f"🏰 StorefrontBridge: Generated premium bridge page at {save_path}")
        return save_path

if __name__ == "__main__":
    sb = StorefrontBridge()
    mock_p = {
        "name": "Ninja SLUSHi",
        "price": "$299.99",
        "image_url": "https://m.media-amazon.com/images/I/71XmC61iVML.jpg",
        "url": "https://amazon.com/dp/B0D5C9SBN2"
    }
    sb.generate_bridge(mock_p)
