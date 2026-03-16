# Mission Control Guide 🎯

## Quick Reference: System Status & Commands

---

## 🚀 Getting Started

### 1. Initial Setup
```bash
# Install dependencies
pip install playwright beautifulsoup4 requests google-generativeai

# Install Playwright browsers
playwright install chromium

# Configure credentials
cp .env.template .env
# Edit .env with your actual credentials
```

### 2. First-Time Platform Authentication

Each platform requires initial manual login to establish session:

```bash
# Pinterest - Required for pin distribution
python src/pinterest_bot.py --manual-login

# TikTok - Required for trend discovery and stats
python src/tiktok_bot.py --manual-login

# Linktree - Required for link management
python src/linktree_bot.py --manual-login

# LinkedIn - Optional for B2B distribution
python src/linkedin_bot.py --manual-login
```

**What happens during manual login?**
- Browser opens (visible, not headless)
- You manually log in (handle captchas/2FA)
- System detects successful login
- Session cookies saved automatically
- Future runs use saved session (no re-login needed)

---

## 📊 Mission Status Check

### View Dashboard
```bash
# Generate and open dashboard
open dashboard.html
```

### Check System State
```bash
# Run single agent cycle (includes recheck)
python src/agent_manager.py
```

### Monitor Logs
```bash
# View mission log
cat memory/knowledge_base/mission_log.json | jq .

# View risk history
cat memory/knowledge_base/risk_history.json | jq .

# View latest trends
cat data/trends/latest_trends.json | jq .
```

---

## 🎮 Platform-Specific Commands

### Pinterest Bot
```bash
# Manual login
python src/pinterest_bot.py --manual-login

# The bot runs automatically through agent_manager.py
# Manual pin creation can be done by importing:
# from src.pinterest_bot import PinterestBot
# bot = PinterestBot()
# bot.create_pin("image.jpg", "Title", "Description", "https://link.com")
```

### TikTok Bot
```bash
# Manual login
python src/tiktok_bot.py --manual-login

# Check account stats
python src/tiktok_bot.py --stats

# Check trending sounds/hashtags
python src/tiktok_bot.py --trending
```

### Linktree Bot
```bash
# Manual login
python src/linktree_bot.py --manual-login

# Add a new link
python src/linktree_bot.py --add-link "Product Name" "https://amzn.to/xyz"

# Get analytics
python src/linktree_bot.py --analytics
```

### LinkedIn Bot
```bash
# Manual login via code import
python -c "from src.linkedin_bot import LinkedInBot; bot = LinkedInBot(); import sys; sys.argv.append('--manual-login')"

# The bot runs automatically through agent_manager.py for distribution
```

---

## 🔍 Mission Stages Explained

### Stage 1: Setup
- **Status:** Initial configuration
- **Action:** Configure .env and authenticate platforms
- **Output:** Valid credentials and saved sessions

### Stage 2: Opportunity Discovery
- **Agent:** Opportunity Hunter
- **Action:** Scans TikTok, Amazon, Pinterest for trends
- **Output:** `data/trends/latest_trends.json`
- **Next:** Automatically proceeds to niche scoring

### Stage 3: Product Validation
- **Agent:** Execution Agent
- **Action:** Discovers products matching approved niches
- **Output:** `data/products/selected_products.json`
- **Criteria:** Rating ≥4.3, Reviews ≥500, Price <$40

### Stage 4: Content Production
- **Agent:** Execution Agent
- **Action:** Generates SEO content + downloads videos
- **Output:** `data/assets/*.json` (with video paths)
- **Tools:** AI Generator (Gemini), TikTok Engine

### Stage 5: Distribution
- **Agent:** Execution Agent → Platform Bots
- **Action:** Posts content to Pinterest/LinkedIn
- **Safety:** Humanizer Guard checks health before posting
- **Output:** Live pins/posts with affiliate links

### Stage 6: Verification
- **Agent:** Verification & Healing Agent
- **Action:** Confirms posts are live and links work
- **Output:** Verification logs in mission log
- **Next:** If passed → Optimization, If failed → Healing

### Stage 7: Healing
- **Agent:** Verification & Healing Agent
- **Action:** Repairs broken links, fixes authentication issues
- **Safety:** Self-healing with cooldown enforcement
- **Output:** Restored system health

### Stage 8: Optimization
- **Agent:** Growth & Memory Agent
- **Action:** Analyzes patterns for revenue optimization
- **Learning:** Identifies successful hooks and formats
- **Output:** Updated pattern intelligence

### Stage 9: Scaling
- **Agent:** Growth & Memory Agent
- **Action:** Expands winners to additional platforms
- **Strategy:** 80/20 rule (80% proven, 20% experimental)
- **Output:** Multi-platform distribution

---

## 🛡️ Safety & Troubleshooting

### Understanding Humanizer Guard

**Risk Levels:**
- **Level 0 (Green):** Normal operations
- **Level 1 (Yellow):** Slow loading detected → Increased delays
- **Level 2 (Orange):** Captcha/rate limit → 60 min cooldown
- **Level 3 (Red):** Automation detected → 24 hr cooldown + reroute

### Common Issues & Solutions

#### "Session expired or missing"
```bash
# Re-authenticate the platform
python src/[platform]_bot.py --manual-login
```

#### "COOLDOWN ACTIVE"
- **Cause:** Humanizer Guard detected risk
- **Action:** Wait for cooldown or switch to offline tasks
- **Check:** `cat memory/knowledge_base/risk_log.json`

#### "No internet connectivity"
- **Cause:** Network down
- **Action:** Humanizer auto-retries 5 times with 10s delays
- **Manual:** Check internet connection

#### "Platform actions restricted"
- **Cause:** Risk Level ≥2 active
- **Action:** System auto-reroutes to research tasks
- **Manual:** Review risk history for signals

#### Login fails with captcha
- **Solution:** Use `--manual-login` mode
- **Benefit:** You solve captcha, system saves session
- **Future:** No captcha needed (cookie-based auth)

### Debug Screenshots
All bots save screenshots on errors:
```bash
# Pinterest
ls sessions/pinterest/*.png

# TikTok
ls sessions/tiktok/*.png

# Linktree
ls sessions/linktree/*.png

# LinkedIn
ls sessions/linkedin/*.png
```

---

## 📈 Performance Monitoring

### Revenue Tracking
```bash
# View revenue signals (clicks/sales)
python -c "from src.skills.revenue_tracker import RevenueTracker; rt = RevenueTracker(); print(rt.get_summary())"
```

### Platform Health Check
```bash
# Check all platform health status
python -c "from src.skills.humanizer_guard import HumanizerGuard; hg = HumanizerGuard(); print('Pinterest:', hg.check_health('Pinterest')); print('TikTok:', hg.check_health('TikTok')); print('Linktree:', hg.check_health('Linktree'))"
```

### Session Status
```bash
# Check saved sessions
ls -la sessions/*/cookies.json

# Pinterest session
cat sessions/pinterest/cookies.json | jq '. | length'

# TikTok session
cat sessions/tiktok/cookies.json | jq '. | length'

# Linktree session
cat sessions/linktree/cookies.json | jq '. | length'
```

---

## 🔄 Autonomous Operation

### Single Cycle
```bash
# Run one complete mission cycle
python src/agent_manager.py
```

### Continuous Operation
```bash
# Run scheduler in background (hourly cycles)
nohup python -c "from src.scheduler import Scheduler; s = Scheduler(); s.run_continuously(3600)" &

# Check if running
ps aux | grep scheduler
```

### Stop Autonomous Mode
```bash
# Find process ID
ps aux | grep scheduler

# Kill process
kill [PID]
```

---

## 📋 Data Management

### Clear Cache (Fresh Start)
```bash
# Remove trends
rm -rf data/trends/*

# Remove niches
rm -rf data/niches/*

# Remove products
rm -rf data/products/*

# Remove assets
rm -rf data/assets/*

# Keep sessions (don't delete!)
# Sessions contain authentication cookies
```

### Backup Important Data
```bash
# Backup sessions (critical!)
tar -czf sessions_backup_$(date +%Y%m%d).tar.gz sessions/

# Backup memory
tar -czf memory_backup_$(date +%Y%m%d).tar.gz memory/

# Backup data
tar -czf data_backup_$(date +%Y%m%d).tar.gz data/
```

### Restore Sessions
```bash
# Extract backup
tar -xzf sessions_backup_YYYYMMDD.tar.gz

# Verify
ls -la sessions/*/cookies.json
```

---

## 🎯 Mission Objectives

### Primary Goal
**Revenue Target:** $100/month (Initial)
**Strategy:** Affiliate marketing through multi-platform distribution
**Automation Level:** 95% autonomous (5% human oversight)

### Success Metrics
- **Clicks:** Track via Linktree analytics
- **Sales:** Monitor via Amazon Associates dashboard
- **Engagement:** Pinterest/LinkedIn post performance
- **Safety:** Zero platform bans/restrictions

### Daily Checklist
- [ ] Check dashboard for system status
- [ ] Review risk logs for any warnings
- [ ] Verify sessions are still valid
- [ ] Monitor revenue tracker signals
- [ ] Review new opportunities discovered

---

## 🚨 Emergency Procedures

### Platform Ban/Restriction
1. **Stop immediately:** System auto-stops via Humanizer Guard
2. **Review logs:** Check `memory/knowledge_base/risk_history.json`
3. **Wait cooldown:** Respect enforced cooldown period
4. **Manual review:** Inspect platform account directly
5. **Adjust strategy:** Reduce posting frequency if needed

### Account Lockout
1. **Don't panic:** Sessions are saved
2. **Manual login:** Use `--manual-login` to re-authenticate
3. **Check 2FA:** Ensure 2FA codes are accessible
4. **Update credentials:** If password changed, update `.env`

### System Crash
1. **Check logs:** `memory/knowledge_base/mission_log.json`
2. **Verify data:** Ensure data pipelines intact
3. **Restart:** Run `python src/agent_manager.py`
4. **Monitor:** Watch first cycle for errors

---

## 💡 Pro Tips

### Maximize Safety
- Use `HEADLESS_BROWSER=True` for stealth (after initial login)
- Never run multiple instances simultaneously
- Respect cooldowns (they protect your accounts)
- Monitor risk logs daily

### Optimize Performance
- Keep sessions fresh (re-login monthly)
- Clear browser cache periodically
- Use manual login for captcha-heavy platforms
- Test new niches in small batches

### Scale Intelligently
- Start with 3-5 posts/day
- Gradually increase as trust builds
- Monitor platform health constantly
- Diversify across multiple niches

---

## 📚 Additional Resources

- **System Architecture:** See `SYSTEM_ARCHITECTURE.md`
- **Core Skills:** See `CORE_SKILLS.md`
- **Setup Guide:** See `README.md`
- **Code Documentation:** Inline comments in all modules

---

## 🆘 Support

### Report Issues
```bash
# Screenshot the error
# Check relevant logs
# Note the stage/action when error occurred
# Contact: Use /reportbug if available
```

### Community
- Review `CORE_SKILLS.md` for agent explanations
- Check `SYSTEM_ARCHITECTURE.md` for technical details
- Inspect bot code for customization

---

*Mission Control: Your Command Center for the Maziwa Engine* 🚀
