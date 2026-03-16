# Security Guide 🛡️

This project implements several security layers to protect both your **Platform Accounts** (Pinterest, TikTok, etc.) and your **Local Machine**.

## 1. Machine Security (Docker Isolation)

Running the project under Docker provides a sandbox environment. This prevents the bot from accessing your host files directly and limits the impact of any potential vulnerabilities.

### Security Measures Implemented:
*   **Non-Root User:** The Docker container runs as `botuser`, not `root`. Even if an attacker gains control inside the container, they cannot easily escape to the host.
*   **Resource Limits:** The `docker-compose.yml` limits memory to 2GB and CPUs to 1.5 to prevent the bot from consuming all host resources.
*   **No New Privileges:** Prevents processes from gaining additional privileges within the container.
*   **Volume Mapping:** Only specific, necessary directories are shared between the host and container (`sessions`, `data`, `memory`, `metrics`, `downloads`).

### Running Securely:
1. Ensure your `.env` file is NOT committed to version control.
2. Run `docker-compose up -d` to start the bot in the background.

## 2. Platform Security (Humanizer & Guard)

The bot includes several features to mimic human behavior and avoid platform bans.

*   **Humanizer Guard:** Monitors for "Risk Signals" (captchas, rate limits, warnings). If detected, it automatically halts actions and enforces a cooldown (up to 24 hours).
*   **Session Persistence:** Uses cookie-based authentication after a one-time manual login. This minimizes login attempts, which is a common trigger for automation detection.
*   **Randomized Delays:** Implements jitter and varying wait times between actions.

## 3. Best Practices for Users

*   **Manual Login:** Always perform the initial login yourself using the `--manual-login` flag. Never share your `.env` file or the `sessions/` directory.
*   **API Keys:** Use restricted API keys where possible (e.g., Google Gemini keys with limited scopes).
*   **Updates:** Regularly update the Docker base image and dependencies to get the latest security patches.

## 4. How to Rotate Credentials

If you suspect a breach:
1. Stop the bot: `docker-compose down`
2. Change your passwords on the platforms (Pinterest, TikTok, Amazon).
3. Update `.env` with new credentials/API keys.
4. Delete the `sessions/` content for the affected platform.
5. Re-authenticate using the `--manual-login` process.
6. Restart Docker: `docker-compose up -d`
