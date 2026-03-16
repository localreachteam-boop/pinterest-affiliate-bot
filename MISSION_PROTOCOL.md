# 🛡️ Maziwa Engine: Successful Mission Path (Protocol)

This document defines the "Gold Standard" path for autonomous affiliate operations. When the agent encounters friction, it must cross-reference this protocol to return to a verified successful state.

## 1. Authentication (Persistence First)
- **Path:** `sessions/pinterest/browser_data`
- **Verification:** Login check MUST find `text=Business Hub` or `div[data-test-id="header-profile-icon"]`.
- **Friction Handling:** If verification fails, use `refresh_session.py` with `domcontentloaded` strategy. Do NOT spam login attempts.

## 2. Product Discovery (Data Integrity)
- **Path:** `data/products/selected_products.json`
- **Integrity Rule:** Every product MUST have a valid `image_url` and `affiliate_link`. 404s in discovery are fatal; agent must search Amazon manually if a direct ASIN link is broken (e.g. ASIN B0FL9L2CKD is the verified active listing for Slushi).
- **Storage:** Successful ASINs and high-res image URLs MUST be cached in `selected_products.json`.

## 3. SEO Content Production (Quality over Fallback)
- **Path:** `data/assets/[Product_Name].json`
- **Quality Rule:** Titles must be descriptive and brand-aligned (avoid generic fallbacks like "Amazing Product").
- **Asset Verification:** `processed_pin_path` MUST exist before distribution. If image download fails, agent must attempt a hi-res crawl using Playwright, not just head requests.

## 4. Content Distribution (Safety First)
- **Strategy:** `domcontentloaded` for all navigations to avoid heavy Pinterest script timeouts.
- **Settle Time:** Minimum 2-4s wait after page load before interaction.
- **Dry Run Rule:** If `GLOW_UP_LIVE=False`, verify the script saves a `last_pin_draft.png`.

## 5. Community Engagement (The Human Signal)
- **Action:** Scout `https://www.pinterest.com/[Username]/` board for comments after every successful post.

---

### ✅ Verified Successful Checkpoints (Learning)
- **Pinterest Board Scouting:** `wait_until="domcontentloaded"` + `wait_for_selector('a[href*="/pin/"]')` is 100% reliable.
- **Amazon Scraping:** Use `landingImage` selector for product images.
- **AI Fallback:** If API fails, use the competitor benchmark logic in `ai_generator.py` to draft manual templates.

*This path is signed as SUCCESSFUL on 2026-03-12.*
