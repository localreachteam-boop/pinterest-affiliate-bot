#!/usr/bin/env python3
"""
Automated Trend Refresh Script
Run this periodically (e.g., via cron) to keep trends fresh

Usage:
    python refresh_trends.py           # Normal refresh
    python refresh_trends.py --force  # Force refresh ignoring cache
"""
import argparse
import sys
import os

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.skills.trend_harvester import TrendHarvester
from src.skills.humanizer import Humanizer

def main():
    parser = argparse.ArgumentParser(description='Refresh trending topics')
    parser.add_argument('--force', action='store_true', help='Force refresh ignoring cache')
    args = parser.parse_args()
    
    print("🔄 ======================================")
    print("   TREND REFRESH AUTOMATION")
    print("   ======================================")
    
    harvester = TrendHarvester()
    
    try:
        trends = harvester.refresh_trends(force=args.force)
        
        print(f"\n✅ SUCCESS: {len(trends)} trends refreshed")
        print("\n📊 Top 5 Trending Topics:")
        for i, trend in enumerate(trends[:5], 1):
            print(f"   {i}. {trend.get('topic')} ({trend.get('platform')})")
        
        # Notify via Discord if webhook configured
        discord_webhook = os.getenv('DISCORD_WEBHOOK_URL')
        if discord_webhook and args.force:
            try:
                import requests
                payload = {
                    "content": f"📈 Trends refreshed: {len(trends)} topics loaded",
                    "embeds": [{
                        "title": "Trend Refresh Complete",
                        "fields": [
                            {"name": "Topics", "value": len(trends), "inline": True},
                            {"name": "Top Trend", "value": trends[0].get('topic', 'N/A')[:50], "inline": True}
                        ]
                    }]
                }
                requests.post(discord_webhook, json=payload, timeout=5)
            except:
                pass
                
        return 0
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
