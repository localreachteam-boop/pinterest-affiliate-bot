
from src.skills.quality_checker import QualityChecker
import json
import os

def run_quality_demonstration():
    print("🛡️ QUALITY PIPELINE DEMONSTRATION")
    print("="*50)
    
    checker = QualityChecker()
    
    # Case 1: Perfect Product
    perfect_product = {
        "title": "Micomlan Led Desk Lamp with Clamp (Verified)",
        "description": "High quality architect lamp with eye protection and ultra bright LED.",
        "url": "https://www.amazon.com/dp/B0BNHNG5CY",
        "is_available": True,
        "image_url": "https://m.media-amazon.com/images/I/71-Xy7Q-W8L._AC_SL1500_.jpg"
    }
    
    # Case 2: Out of Stock Product
    oos_product = {
        "title": "Legacy Office Chair (Discontinued)",
        "description": "Old style chair.",
        "url": "https://www.amazon.com/dp/B0DEBUG_OOS",
        "is_available": False,
        "image_url": "https://example.com/chair.jpg"
    }
    
    # Case 3: Missing Link (Critical Failure)
    missing_link_product = {
        "title": "Cloud Gaming Mouse",
        "description": "Fast mouse.",
        "image_url": "https://example.com/mouse.jpg"
    }

    test_cases = [perfect_product, oos_product, missing_link_product]
    
    for i, product in enumerate(test_cases, 1):
        print(f"\n▶️ Test Case {i}: {product['title']}")
        report = checker.check_product(product)
        if report["passed"]:
            print("🚀 STATUS: READY FOR DISTRIBUTION")
        else:
            print(f"🛑 STATUS: REJECTED - Issues: {', '.join(report['issues'])}")

    print("\n" + "="*50)
    print("✅ Quality Checker effectively protects the business by filtering dead links and unavailable products.")

if __name__ == "__main__":
    run_quality_demonstration()
