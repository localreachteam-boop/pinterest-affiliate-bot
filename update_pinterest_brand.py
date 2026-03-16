import os
import sys
from dotenv import load_dotenv

# Add the root directory to sys.path to allow imports from src
sys.path.append(os.getcwd())

from src.pinterest_bot import PinterestBot

def update_brand():
    load_dotenv()
    print("🎨 Updating Alula Store Brand Identity on Pinterest...")
    
    bot = PinterestBot()
    logo_path = "data/assets/branding/logo.png"
    
    if not os.path.exists(logo_path):
        print(f"❌ Logo not found at {logo_path}")
        return

    # Set GLOW_UP_LIVE to True temporarily to ensure the update is saved
    os.environ["GLOW_UP_LIVE"] = "True"
    
    success = bot.update_profile(
        name="Alula Store | Viral Home Finds",
        bio="Curating the most innovative and viral gadgets for your home. ✨ Daily hacks and must-have Amazon finds.",
        website="https://linktr.ee/alulastore", # Placeholder, replace with real link if available
        logo_path=logo_path
    )
    
    if success:
        print("✅ Brand synchronization complete!")
    else:
        print("❌ Brand synchronization failed.")

if __name__ == "__main__":
    update_brand()
