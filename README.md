# Pinterest Affiliate Automation Bot

This project automates the workflow of downloading TikTok videos, extracting Amazon product data, generating SEO-optimized descriptions using AI, and posting them as Pins to Pinterest.

## Project Structure
- `src/`: Core logic modules
  - `tiktok_engine.py`: Video downloading & watermark removal
  - `amazon_engine.py`: Product data extraction
  - `ai_generator.py`: SEO content generation via Gemini
  - `pinterest_bot.py`: Browser automation for posting
- `setup.py`: Environment setup and dependency list
- `.env.template`: Template for required API keys and credentials

## Getting Started
1. **Workspace**: Open `/home/test002/.gemini/antigravity/scratch/pinterest-affiliate-bot`
2. **Setup**: Run `python setup.py` to see required dependencies.
3. **Configure**: Copy `.env.template` to `.env` and add your credentials.
4. **Dry Run**: Run `python dry_run.py` (coming next) to test with one product.
# pinterest-affiliate-bot
