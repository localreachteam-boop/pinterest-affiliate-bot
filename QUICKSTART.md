# Quick Start Guide 🚀

Get the Maziwa Engine running in 10 minutes!

---

## Prerequisites

- Python 3.9+
- Internet connection
- Platform accounts (Pinterest, TikTok, Linktree)
- Google Gemini API key

---

## Step 1: Install Dependencies (2 min)

```bash
# Install Python packages
pip install playwright beautifulsoup4 requests google-generativeai

# Install browser
playwright install chromium
```

---

## Step 2: Configure Credentials (3 min)

```bash
# Copy template
cp .env.template .env

# Edit with your credentials
nano .env
# or
code .env
```

**Required fields:**
- `PINTEREST_EMAIL` & `PINTEREST_PASSWORD`
- `TIKTOK_USERNAME` & `TIKTOK_PASSWORD`
- `LINKTREE_USERNAME` & `LINKTREE_PASSWORD`
- `GOOGLE_API_KEY` (Get from https://makersuite.google.com/app/apikey)
- `AMAZON_ASSOCIATE_ID` (Your affiliate tag)

---

## Step 3: Authenticate Platforms (3 min each)

### Pinterest (Required)
```bash
python src/pinterest_bot.py --manual-login
```
1. Browser opens
2. Log in manually (solve any captchas)
3. Wait for "LOGIN DETECTED" message
4. Session saved automatically

### TikTok (Required)
```bash
python src/tiktok_bot.py --manual-login
```
Same process as Pinterest

### Linktree (Required)
```bash
python src/linktree_bot.py --manual-login
```
Same process as Pinterest

### LinkedIn (Optional)
```bash
# Only if you want B2B distribution
python src/linkedin_bot.py --manual-login
```

---

## Step 4: Run First Mission Cycle (2 min)

```bash
# Run single autonomous cycle
python src/agent_manager.py
```

**What happens:**
1. ✅ System performs recheck
2. 🔍 Scans for trends (TikTok, Amazon, Pinterest)
3. 📊 Scores niches by demand/competition
4. 🎯 Discovers products
5. 🎨 Generates SEO content
6. 📤 Creates draft pins (no publish yet on first run)
7. 📊 Updates dashboard

---

## Step 5: View Dashboard

```bash
# Open in browser
open dashboard.html
# or
xdg-open dashboard.html
```

**Dashboard shows:**
- Current mission stage
- Active blockers
- Revenue signals
- System health

---

## Quick Command Reference

### Check Mission Status
```bash
python src/agent_manager.py
```

### Test Individual Bots
```bash
# TikTok stats
python src/tiktok_bot.py --stats

# Linktree analytics
python src/linktree_bot.py --analytics
```

### Monitor Logs
```bash
# Mission log
cat memory/knowledge_base/mission_log.json

# Risk history
cat memory/knowledge_base/risk_history.json
```

### Re-authenticate (if session expires)
```bash
python src/[platform]_bot.py --manual-login
```

---

## Common First-Run Issues

### "Session expired or missing"
**Solution:** Run `--manual-login` for that platform

### "No internet connectivity"
**Solution:** Check network, system retries automatically

### "GOOGLE_API_KEY not found"
**Solution:** Set API key in `.env` file

### Captcha appears during login
**Solution:** Solve it manually, system waits for you

---

## Understanding the Output

### Stage 2: Opportunity Discovery
```
🚀 opportunity_hunter: Scanning for new missions...
✅ Found 15 trends on TikTok
✅ Found 10 products on Amazon
```
**Meaning:** System found potential niches

### Stage 3: Product Validation
```
🚀 execution_agent: Validating products...
✅ 3 products meet criteria (rating ≥4.3)
```
**Meaning:** Products filtered by quality

### Stage 4: Content Production
```
🚀 execution_agent: Generating SEO assets...
✅ Full Asset package created for Product X
```
**Meaning:** Ready to distribute

### Stage 5: Distribution
```
🚀 execution_agent: Initiating Pinterest Distribution...
✅ Pin draft prepared successfully
```
**Meaning:** Content posted (or drafted)

---

## Safety Features Active

✅ **Humanizer:** Random delays, human-like typing  
✅ **Session Manager:** Cookie-based auth (minimize logins)  
✅ **Humanizer Guard:** Risk detection & cooldowns  
✅ **Self-Healing:** Auto-repair broken links  
✅ **Network Resilience:** Auto-retry on failures  

---

## What's Next?

### Daily Operations
1. Check dashboard daily
2. Review risk logs
3. Monitor revenue signals via Linktree analytics

### Scaling Up
1. Start with 3-5 posts/day
2. Monitor platform health
3. Gradually increase frequency
4. Expand to more niches

### Advanced Features
- **Continuous Mode:** Run 24/7 with scheduler
- **Multi-Platform:** Expand to LinkedIn/YouTube
- **Pattern Learning:** System learns what works
- **Revenue Optimization:** Focus on winning products

---

## Next Steps Documentation

- **Full Architecture:** Read `SYSTEM_ARCHITECTURE.md`
- **Mission Control:** Read `MISSION_CONTROL.md` for all commands
- **Core Skills:** Read `CORE_SKILLS.md` for agent details

---

## Troubleshooting

### Still stuck?
1. Check `sessions/[platform]/debug_*.png` screenshots
2. Review error messages in terminal
3. Verify `.env` credentials are correct
4. Try re-authenticating with `--manual-login`

### Platform-specific help
- **Pinterest issues:** Check `sessions/pinterest/`
- **TikTok issues:** Check `sessions/tiktok/`
- **Linktree issues:** Check `sessions/linktree/`

---

## Success Indicators

✅ All platforms authenticated (cookies saved)  
✅ First cycle completes without errors  
✅ Dashboard shows current stage  
✅ Trends discovered in `data/trends/`  
✅ No risk alerts in guard logs  

---

**Congratulations! 🎉**  
Your Maziwa Engine is operational and ready for autonomous affiliate marketing!

---

*For detailed operations, see MISSION_CONTROL.md*
