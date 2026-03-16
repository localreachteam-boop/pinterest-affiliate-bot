import os
import random
from moviepy import ImageClip, TextClip, CompositeVideoClip, ColorClip, vfx
from PIL import Image, ImageFilter

class VideoStudio:
    """
    Skill: VIDEO_STUDIO 🎬
    Purpose: Transform product images into high-energy, CapCut-style Video Pins
    using automatic zooming, panning backgrounds, and animated overlays.
    """
    def __init__(self, output_dir="data/assets/video_pins"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        self.target_size = (720, 1280) # 9:16 vertical ratio for social media
        
        self.themes = [
            {"name": "Pearl", "bg": (255, 255, 255), "text": (30, 30, 30), "accent": (212, 175, 55)},
            {"name": "Arctic", "bg": (173, 216, 230), "text": (0, 33, 71), "accent": (0, 33, 71)},
            {"name": "Desert", "bg": (255, 228, 196), "text": (126, 46, 31), "accent": (126, 46, 31)},
            {"name": "Mint", "bg": (152, 251, 152), "text": (46, 139, 87), "accent": (46, 139, 87)},
            {"name": "Golden", "bg": (255, 215, 0), "text": (184, 134, 11), "accent": (184, 134, 11)},
            {"name": "Midnight", "bg": (0, 0, 0), "text": (255, 255, 255), "accent": (212, 175, 55)}
        ]

    def create_viral_video(self, image_path, hook_text, product_name, duration=5, theme_name=None):
        """
        Creates a high-quality video pin with CapCut-style animations.
        """
        theme = next((t for t in self.themes if t["name"] == theme_name), random.choice(self.themes))
        output_filename = f"VIDEO_{theme['name']}_{product_name.replace(' ', '_')[:20]}_{random.randint(100,999)}.mp4"
        save_path = os.path.join(self.output_dir, output_filename)

        print(f"🎬 VideoStudio: Creating '{theme['name']}' video for {product_name}...")
        
        try:
            # 1. Background Layer (Blurred & Panning)
            # Create a blurred version of the product for the background
            raw_img = Image.open(image_path).convert("RGB")
            # Resize to fit height and then some for panning
            bg_size = (int(self.target_size[0] * 1.5), self.target_size[1])
            bg_blur = raw_img.resize(bg_size, Image.Resampling.LANCZOS)
            bg_blur = bg_blur.filter(ImageFilter.GaussianBlur(50))
            
            # Brightness adjustment
            brightness = 0.5 if theme["bg"][0] < 128 else 0.8
            bg_blur = bg_blur.point(lambda p: int(p * brightness))
            
            bg_path = "/tmp/bg_blur.jpg"
            bg_blur.save(bg_path)
            
            bg_clip = ImageClip(bg_path).with_duration(duration)
            # Add a slow panning effect
            bg_clip = bg_clip.with_position(lambda t: ('center', 'center')) # Placeholder for real pan
            
            # 2. Product Layer (The "Power Zoom")
            # Transparent product image
            p_img = Image.open(image_path).convert("RGBA")
            # Simple white-to-alpha for now (mirroring CreativeStudio)
            data = p_img.getdata()
            new_data = []
            for item in data:
                if item[0] > 240 and item[1] > 240 and item[2] > 240:
                    new_data.append((255, 255, 255, 0))
                else:
                    new_data.append(item)
            p_img.putdata(new_data)
            
            p_raw_path = "/tmp/product_alpha.png"
            p_img.save(p_raw_path)
            
            product_clip = ImageClip(p_raw_path).with_duration(duration)
            # Resize to fit
            product_clip = product_clip.with_effects([vfx.Resize(width=600)])
            
            # The Power Zoom Effect (Keyframing)
            product_clip = product_clip.with_effects([vfx.Resize(lambda t: 1.0 + 0.1 * t/duration)])
            product_clip = product_clip.with_position(('center', 'center'))

            # 3. Text Overlays (High-Impact Hooks)
            # Floating Header Box (Glassmorphism)
            is_dark_theme = theme["bg"][0] < 128
            header_color = (0, 0, 0) if not is_dark_theme else (255, 255, 255)
            text_color = "white" if not is_dark_theme else "black"
            
            font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
            if not os.path.exists(font_path):
                font_path = "DejaVu-Sans-Bold" # Fallback
            
            header_box = ColorClip(size=(650, 150), color=header_color).with_opacity(0.7).with_duration(duration)
            header_box = header_box.with_position(('center', 150))
            
            txt_hook = TextClip(
                text=hook_text.upper(),
                font_size=50,
                color="white", # Using standard names for text is usually fine if pillow supports it
                font=font_path,
                size=(600, None),
                method="caption"
            ).with_duration(duration)
            txt_hook = txt_hook.with_position(('center', 180))
            
            # Use theme text color for hook to ensure contrast (if not using obsidian glass)
            # Actually white is safer on dark glass.
            
            # 4. CTA Button (Pulse Effect)
            cta_color = theme["accent"] # Already a tuple
            
            cta_box = ColorClip(size=(400, 80), color=cta_color).with_duration(duration)
            cta_box = cta_box.with_position(('center', 1050))
            
            txt_cta = TextClip(
                text="SHOP NOW →",
                font_size=35,
                color="white",
                font=font_path
            ).with_duration(duration)
            txt_cta = txt_cta.with_position(('center', 1070))

            # 5. Composite & Render
            final_video = CompositeVideoClip([
                bg_clip,
                product_clip,
                header_box,
                txt_hook,
                cta_box,
                txt_cta
            ], size=self.target_size)
            
            final_video.write_videofile(save_path, fps=24, codec="libx264", audio=False)
            print(f"✅ Video Saved: {save_path}")
            return save_path

        except Exception as e:
            print(f"❌ VideoStudio Error: {e}")
            import traceback
            traceback.print_exc()
            return None

if __name__ == "__main__":
    # Test
    vs = VideoStudio()
    # Assuming we have a test image
    # vs.create_viral_video("data/assets/images/test.jpg", "AMAZON FIND", "Test Product")
