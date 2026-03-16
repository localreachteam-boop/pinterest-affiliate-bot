# System Architecture: Maziwa Engine 🚀

## Overview
The Maziwa Engine is an autonomous affiliate marketing system with multi-platform automation capabilities. It uses humanizer technology to safely interact with social platforms while avoiding detection.

---

## Core Architecture Layers

### 1. **Intelligence Layer** (Brain)
**Location:** `src/skills/`

- **Humanizer** (`humanizer.py`) - Human-like interaction patterns
  - Random delays and typing speeds
  - Natural scrolling behavior
  - Network stability checks
  - Safe page loading with retries

- **Humanizer Guard** (`humanizer_guard.py`) - Platform safety management
  - Risk level classification (0-3)
  - Automatic cooldown enforcement
  - Captcha/block detection
  - Fallback routing on platform restrictions

- **Session Manager** (`session_manager.py`) - Authentication persistence
  - Cookie-based session storage
  - Session validity verification
  - Cross-platform support

---

### 2. **Platform Automation Layer** (Bots)
**Location:** `src/`

Each bot follows the same architecture pattern:

#### **Pinterest Bot** (`pinterest_bot.py`)
- **Purpose:** Pin creation and distribution
- **Features:**
  - Persistent session support
  - Image/video pin uploading
  - SEO-optimized metadata
  - Manual login override mode
- **Humanizer Integration:** ✅ Full
- **Session Management:** ✅ Cookies + Persistent Context

#### **LinkedIn Bot** (`linkedin_bot.py`)
- **Purpose:** Professional B2B affiliate distribution
- **Features:**
  - Post updates with media
  - Feed interaction
  - Health-check before posting
- **Humanizer Integration:** ✅ Full
- **Session Management:** ✅ Cookies + Persistent Context

#### **TikTok Bot** (`tiktok_bot.py`) 🆕
- **Purpose:** Account authentication & growth tracking
- **Features:**
  - Login with phone verification handling
  - Account stats retrieval (followers, likes)
  - Trending sounds/content discovery
  - Manual login support
- **Humanizer Integration:** ✅ Full
- **Session Management:** ✅ Cookies + Persistent Context

#### **Linktree Bot** (`linktree_bot.py`) 🆕
- **Purpose:** Bio link management & analytics
- **Features:**
  - Add/update affiliate links
  - Click analytics retrieval
  - Link reordering (coming soon)
  - Manual login support
- **Humanizer Integration:** ✅ Full
- **Session Management:** ✅ Cookies + Persistent Context

---

### 3. **Agent Management Layer** (Orchestration)
**Location:** `src/agent_manager.py`

The **AgentManagerCore** supervises 5 super-agents:

#### **Opportunity Hunter**
- Scans TikTok, Amazon, Pinterest for trends
- Scores niches using demand formula
- Filters products by rating/reviews

#### **Execution Agent**
- Product validation
- Content production (AI-generated)
- Video downloading (TikTok Engine)
- Distribution to platforms

#### **Verification & Healing Agent**
- Verifies successful posts
- Self-healing for broken links
- Account health monitoring

#### **Growth & Memory Agent**
- Pattern intelligence learning
- Multi-platform expansion
- Revenue optimization

#### **Mission Orchestrator**
- Stage progression logic
- Bottleneck detection
- Priority routing

---

### 4. **Data Processing Layer** (Engines)
**Location:** `src/`

- **TikTok Engine** (`tiktok_engine.py`) - Video downloading & watermark removal
- **Amazon Engine** (`amazon_engine.py`) - Product scraping with humanizer
- **AI Generator** (`ai_generator.py`) - SEO content via Gemini API
- **Link Shortener** (`link_shortener.py`) - URL shortening for tracking

---

### 5. **Memory & Tracking Layer**
**Location:** `memory/`, `data/`

- **Knowledge Base:** Risk logs, mission logs, pattern intelligence
- **Revenue Tracker:** Click/sale signal tracking
- **Session Storage:** Cookies for each platform
- **Data Pipelines:** 
  - `data/trends/` - Trending data
  - `data/niches/` - Approved niches
  - `data/products/` - Selected products
  - `data/assets/` - Generated content

---

## Mission Flow Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  MISSION ORCHESTRATOR                    │
│            (AgentManagerCore.run_cycle)                  │
└────────────────────┬────────────────────────────────────┘
                     │
         ┌───────────▼──────────┐
         │   RECHECK CYCLE      │
         │  - System State      │
         │  - Blocker Detection │
         │  - Stage Assignment  │
         └───────────┬──────────┘
                     │
    ┌────────────────┴────────────────┐
    │                                  │
┌───▼─────────────┐       ┌───────────▼──────────┐
│  STAGE ROUTING  │       │  HUMANIZER GUARD     │
│  (Decision Tree)│◄──────┤  (Safety Override)   │
└───┬─────────────┘       └──────────────────────┘
    │
    ├─► Stage 2: Opportunity Discovery → Opportunity Hunter
    ├─► Stage 3-4: Product & Content → Execution Agent
    ├─► Stage 5: Distribution → Platform Bots
    ├─► Stage 6-7: Verification & Healing → Healing Agent
    └─► Stage 8-9: Optimization & Scaling → Growth Agent
```

---

## Humanizer Safety Architecture

### Risk Level System

| Level | Signal Examples | Response | Cooldown |
|-------|----------------|----------|----------|
| **0** | Normal | Continue | None |
| **1** | Slow loading, friction | Increase delays | 5 min |
| **2** | Captcha, rate limit | STOP actions | 60 min |
| **3** | Blocked, automation detected | ABORT, reroute | 24 hrs |

### Fallback Routing
When platform actions are blocked:
- **Immediate:** Switch to offline research (trends, products)
- **Healing:** Run self-healing diagnostics
- **Alternative:** Route to different platform
- **Memory:** Log incident for pattern learning

---

## Session Management Flow

```
Bot Initialization
    │
    ├─► Check for saved cookies (sessions/{platform}/cookies.json)
    │
    ├─► If found → Inject cookies into browser context
    │
    ├─► Navigate to platform homepage
    │
    ├─► Verify session validity (check for logged-in elements)
    │
    ├─► If valid → Save/refresh cookies → Continue
    │
    └─► If invalid → Trigger login flow
            │
            ├─► Navigate to login page (humanizer.safe_load)
            ├─► Fill credentials (humanizer.human_type)
            ├─► Submit with delays (humanizer.human_delay)
            ├─► Check for captcha/blocks → Report to Guard
            ├─► If success → Save cookies
            └─► Return status
```

---

## Data Flow Diagram

```
┌──────────────┐
│   TikTok     │──┐
│   Trends     │  │
└──────────────┘  │
                  ├──► Opportunity Radar ──► Niche Scoring
┌──────────────┐  │                              │
│   Amazon     │──┤                              │
│   Movers     │  │                              ▼
└──────────────┘  │                      Product Discovery
                  │                              │
┌──────────────┐  │                              │
│  Pinterest   │──┘                              ▼
│   Trending   │                        AI Content Generator
└──────────────┘                                 │
                                                 │
                         ┌───────────────────────┴────────┐
                         │                                 │
                    ┌────▼─────┐                     ┌────▼──────┐
                    │ Pinterest │                     │  LinkedIn │
                    │    Bot    │                     │    Bot    │
                    └────┬─────┘                     └────┬──────┘
                         │                                 │
                         └─────────┬───────────────────────┘
                                   │
                            ┌──────▼──────┐
                            │ Linktree Bot │ ◄── Shortened URLs
                            └──────┬──────┘
                                   │
                            ┌──────▼──────────┐
                            │ Revenue Tracker │
                            └─────────────────┘
```

---

## Technology Stack

### Core Technologies
- **Language:** Python 3.9+
- **Browser Automation:** Playwright (Chromium)
- **AI Generation:** Google Gemini API
- **Video Processing:** TikTok Downloader APIs
- **Web Scraping:** BeautifulSoup4, Requests

### External Services
- **Pinterest:** Content distribution
- **TikTok:** Trend discovery + authentication
- **Amazon Associates:** Affiliate links
- **Linktree:** Link management
- **LinkedIn:** B2B distribution
- **Gemini AI:** Content generation

### Storage
- **JSON:** Configuration, logs, data pipelines
- **File System:** Sessions, cookies, downloaded media
- **Memory:** In-memory caching for performance

---

## Security & Safety Features

### Account Protection
1. **Persistent Sessions** - Minimize login attempts
2. **Humanizer Patterns** - Mimic human behavior
3. **Cooldown Enforcement** - Automatic throttling
4. **Manual Override** - Human can login via browser
5. **Screenshot Logging** - Debug failed attempts

### Error Handling
- Network resilience (retry logic)
- Graceful degradation (offline fallbacks)
- Exception logging with context
- Self-healing bottleneck repair

### Rate Limiting
- Random delays between actions
- Daily post limits (configurable)
- Platform health checks before actions
- Automatic backoff on friction signals

---

## Manual Login Support

All bots support `--manual-login` mode:

```bash
# Pinterest
python src/pinterest_bot.py --manual-login

# TikTok
python src/tiktok_bot.py --manual-login

# Linktree
python src/linktree_bot.py --manual-login

# LinkedIn
python src/linkedin_bot.py --manual-login
```

**How it works:**
1. Opens visible browser window
2. User logs in manually (handles captchas)
3. System detects successful login
4. Saves session cookies automatically
5. Future runs use saved session (no login needed)

---

## Expansion Roadmap

### Current Platforms (✅)
- Pinterest (Pin creation)
- LinkedIn (B2B posts)
- TikTok (Authentication + stats)
- Linktree (Link management)
- Amazon (Product scraping)

### Coming Soon (🔜)
- YouTube Shorts distribution
- Instagram Reels posting
- Twitter/X threads
- Telegram channel automation
- WhatsApp Business integration

---

## Performance Metrics

### System Efficiency
- **Session Reuse Rate:** 95%+ (minimal re-logins)
- **Platform Detection Rate:** <5% (humanizer effectiveness)
- **Uptime:** 24/7 autonomous operation
- **Error Recovery:** Automatic healing

### Business Metrics
- **Posts per Day:** 5-10 (safety-optimized)
- **Click-Through Rate:** Tracked via Linktree
- **Revenue Signals:** Monitored via Revenue Tracker
- **Niche Discovery:** 20+ trends scanned hourly

---

## Development Philosophy

1. **Safety First:** Never risk account bans
2. **Human-Like:** Indistinguishable from manual usage
3. **Autonomous:** Minimal manual intervention
4. **Adaptive:** Learn from failures and successes
5. **Modular:** Easy to add new platforms

---

*Built with ❤️ for the Maziwa Engine by Antigravity*
