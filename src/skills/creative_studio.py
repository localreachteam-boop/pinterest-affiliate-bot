import os
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageFile

# Enable loading of truncated images to prevent OSError crashes
ImageFile.LOAD_TRUNCATED_IMAGES = True

class CreativeStudio:
    """
    Skill: CREATIVE_STUDIO 🎨
    Purpose: Transform raw product images into high-conversion Pinterest Pins
    by adding viral hooks, backgrounds, and professional branding.
    
    BRAND: Alula Store
    AESTHETIC: Modern, Minimalist, Premium
    """
    def __init__(self, output_dir="data/assets/processed_pins", logo_path="data/assets/branding/logo.png"):
        self.output_dir = output_dir
        self.logo_path = logo_path
        os.makedirs(self.output_dir, exist_ok=True)
        # Standard Pinterest aspect ratio 2:3
        self.target_ratio = (1000, 1500)
        
        # --- Expanded Color Loop (Dynamic Themes for Variety) ---
        self.color_loop = [
            {"name": "Pearl", "bg": (255, 255, 255), "text": (30, 30, 30), "accent": (212, 175, 55)},    # White/Gold
            {"name": "Arctic", "bg": (173, 216, 230), "text": (0, 33, 71), "accent": (0, 33, 71)},     # Light Blue/Navy
            {"name": "Desert", "bg": (255, 228, 196), "text": (126, 46, 31), "accent": (126, 46, 31)}, # Bisque/Terracotta
            {"name": "Mint", "bg": (152, 251, 152), "text": (46, 139, 87), "accent": (46, 139, 87)}, # PaleGreen/SeaGreen
            {"name": "Golden", "bg": (255, 215, 0), "text": (184, 134, 11), "accent": (184, 134, 11)}, # Gold/DarkGoldenRod
            {"name": "Midnight", "bg": (0, 0, 0), "text": (255, 255, 255), "accent": (212, 175, 55)}   # Black/Gold
        ]

    def _get_font(self, size, bold=True):
        """Helper to find a clean font."""
        try:
            # Common Linux font paths
            paths = [
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans.ttf",
                "/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf" if bold else "/usr/share/fonts/truetype/ubuntu/Ubuntu-R.ttf"
            ]
            for path in paths:
                if os.path.exists(path):
                    return ImageFont.truetype(path, size)
            return ImageFont.load_default()
        except:
            return ImageFont.load_default()

    def create_viral_pin(self, image_path, hook_text, product_name, theme_name=None):
        """
        Processes a raw image into a modern branded Pinterest Pin.
        Implements background blurring and randomized "nudging" to ensure originality.
        """
        # Select theme: by name or random from loop
        theme = next((t for t in self.color_loop if t["name"] == theme_name), random.choice(self.color_loop))
        
        try:
            if not os.path.exists(image_path):
                print(f"❌ CreativeStudio: Image not found at {image_path}")
                return None

            try:
                raw_img = Image.open(image_path).convert("RGBA")
            except Exception as e:
                print(f"⚠️ CreativeStudio: Image error for {image_path}: {e}. Attempting recovery...")
                # If image is broken, we can't really proceed, but we try one last thing
                return None
            resample_filter = getattr(Image, 'Resampling', Image).LANCZOS
            
            # --- 1. Canvas Preparation (Premium Blurred Background) ---
            # Create a rich, blurred background based on the product itself
            bg_blur = raw_img.copy().resize(self.target_ratio, resample_filter)
            bg_blur = bg_blur.filter(ImageFilter.GaussianBlur(80))
            
            # Brightness adjustment based on theme
            brightness = 0.4 if theme["bg"][0] < 128 else 0.8
            bg_blur = bg_blur.point(lambda p: int(p * brightness))
            
            # Apply the theme's background tint (Semi-transparent)
            overlay = Image.new("RGBA", self.target_ratio, theme["bg"] + (180,))
            canvas = Image.alpha_composite(bg_blur, overlay)
            
            draw = ImageDraw.Draw(canvas, "RGBA")
            
            # --- 2. Product Presentation (Smart Alpha) ---
            # Most Amazon images have white backgrounds. Let's make white transparent.
            # Convert to RGBA if not already
            p_img = raw_img.convert("RGBA")
            data = p_img.getdata()
            new_data = []
            for item in data:
                # If pixel is near white, make it transparent
                if item[0] > 240 and item[1] > 240 and item[2] > 240:
                    new_data.append((255, 255, 255, 0))
                else:
                    new_data.append(item)
            p_img.putdata(new_data)
            
            # Resize product image to fit center
            max_w, max_h = 850, 900
            p_img.thumbnail((max_w, max_h), resample_filter)
            
            # --- SOFT EDGES (Vignette) ---
            # Create a mask to soften the edges of the product box
            # L mode mask (0=transparent, 255=opaque)
            mask = Image.new("L", p_img.size, 0)
            mask_draw = ImageDraw.Draw(mask)
            mask_draw.rounded_rectangle([0, 0, p_img.size[0], p_img.size[1]], radius=30, fill=255)
            mask = mask.filter(ImageFilter.GaussianBlur(15))
            
            # Combine the smart-alpha with the vignette mask
            orig_alpha = p_img.split()[3]
            # Use darker of the two (multiply) to ensure both transparency and softening apply
            final_alpha = Image.new("L", p_img.size, 0)
            final_alpha.paste(orig_alpha, (0,0))
            final_alpha = Image.eval(final_alpha, lambda p: p) # ensure loaded
            
            # Simple blend: multiply vignette mask with the original alpha
            from PIL import ImageChops
            res_alpha = ImageChops.multiply(orig_alpha, mask)
            p_img.putalpha(res_alpha)
            
            # 🧬 ANTI-DUPLICATE: Slightly rotate and nudge
            rotation = random.uniform(-3, 3)
            p_img = p_img.rotate(rotation, resample=Image.BICUBIC, expand=True)
            
            img_w, img_h = p_img.size
            nudge_x = random.randint(-15, 15)
            nudge_y = random.randint(-15, 15)
            offset = ((self.target_ratio[0] - img_w) // 2 + nudge_x, (self.target_ratio[1] - img_h) // 2 + 100 + nudge_y)
            
            # Drop Shadow for depth
            shadow_mask = p_img.split()[3]
            shadow = Image.new("RGBA", p_img.size, (0, 0, 0, 0))
            shadow_draw = ImageDraw.Draw(shadow)
            shadow_draw.bitmap((0, 0), shadow_mask, fill=(0, 0, 0, 80))
            shadow = shadow.filter(ImageFilter.GaussianBlur(25))
            
            canvas.paste(shadow, (offset[0]+15, offset[1]+15), shadow)
            canvas.paste(p_img, offset, p_img)
            
            # --- 3. Modern Floating Header ---
            header_y = 100
            header_h = 180
            
            # Improved Contrast Logic
            is_dark_theme = theme["bg"][0] < 128
            glass_fill = (0, 0, 0, 180) if not is_dark_theme else (255, 255, 255, 200)
            text_color = (255, 255, 255) if not is_dark_theme else (20, 20, 20)
            
            draw.rounded_rectangle([50, header_y, 950, header_y + header_h], radius=45, fill=glass_fill)
            
            font_hook = self._get_font(70) # Slightly smaller for padding
            hook_text = hook_text.upper()
            
            # Measurement for centering
            if hasattr(draw, 'textbbox'):
                bbox = draw.textbbox((0, 0), hook_text, font=font_hook)
                tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            else: 
                tw, th = draw.textsize(hook_text, font=font_hook)
            
            draw.text(((1000 - tw) // 2, header_y + (header_h - th) // 2 - 5), hook_text, fill=text_color, font=font_hook)

            # --- 4. Call to Action Button ---
            font_cta = self._get_font(46, bold=True)
            cta_text = "SHOP THIS FIND →"
            if hasattr(draw, 'textbbox'):
                bbox = draw.textbbox((0, 0), cta_text, font=font_cta)
                ctw, cth = bbox[2] - bbox[0], bbox[3] - bbox[1]
            else:
                ctw, cth = draw.textsize(cta_text, font=font_cta)
                
            btn_y = 1250
            btn_w, btn_h = ctw + 120, 110
            draw.rounded_rectangle([(1000 - btn_w)//2, btn_y, (1000 + btn_w)//2, btn_y + btn_h], radius=55, fill=theme["accent"])
            draw.text(((1000 - ctw) // 2, btn_y + (btn_h - cth) // 2 - 5), cta_text, fill=(255, 255, 255), font=font_cta)

            # --- 5. Clean Logo Branding ---
            if os.path.exists(self.logo_path):
                logo = Image.open(self.logo_path).convert("RGBA")
                logo.thumbnail((180, 180), resample_filter)
                logo_w, logo_h = logo.size
                # If background is too light, add a subtle logo backing
                if not is_dark_theme:
                     logo_bg = Image.new("RGBA", (logo_w+40, logo_h+20), (255, 255, 255, 100))
                     canvas.paste(logo_bg, ((1000 - logo_w) // 2 - 20, 1370), logo_bg)
                canvas.paste(logo, ((1000 - logo_w) // 2, 1380), logo)

            # --- 6. Save Optimized JPEG ---
            filename = f"ALULA_{theme['name']}_{product_name.replace(' ', '_')[:20]}_{random.randint(100,999)}.png"
            save_path = os.path.join(self.output_dir, filename)
            canvas.convert("RGB").save(save_path, "JPEG", quality=90, optimize=True)
            
            print(f"🎨 CreativeStudio: Dynamic Branded Pin ({theme['name']}) -> {save_path}")
            return save_path

        except Exception as e:
            print(f"❌ CreativeStudio Error: {e}")
            import traceback
            traceback.print_exc()
            return None

if __name__ == "__main__":
    studio = CreativeStudio()
    # Direct test skip logic
    pass
