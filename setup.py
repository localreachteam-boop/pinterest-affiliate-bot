import sys
import os

def main():
    print("Pinterest Affiliate Automation Bot - Setup")
    print("------------------------------------------")
    print("This script will help you configure your environment variables and dependencies.")
    
    dependencies = [
        "playwright",
        "requests",
        "beautifulsoup4",
        "google-generativeai",
        "python-dotenv",
        "pytest"
    ]
    
    print("\nRequired dependencies:")
    for dep in dependencies:
        print(f" - {dep}")
    
    print("\nNext steps:")
    print("1. Install dependencies: pip install " + " ".join(dependencies))
    print("2. Install playwright browsers: playwright install chromium")
    print("3. Create a .env file with your API keys and credentials.")

if __name__ == "__main__":
    main()
