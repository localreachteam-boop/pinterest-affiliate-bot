import discord
from discord.ext import commands
import os
import subprocess
from dotenv import load_dotenv

load_dotenv()

class DiscordCommandListener(commands.Bot):
    """
    Skill: DISCORD_BRIDGE 🌉
    Allows the user to issue commands to the Maziwa Engine via Discord.
    Requires: DISCORD_BOT_TOKEN
    """
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix="!", intents=intents)

    async def on_ready(self):
        print(f"🤖 Discord Bridge Online: Logged in as {self.user}")

    @commands.command(name="status")
    async def status(self, ctx):
        """Get the current status of the engine."""
        await ctx.send("🔍 Checking mission status...")
        # In a real scenario, this would read the mission_log.json
        try:
            with open("dashboard.html", "r") as f:
                # We can't send the full HTML, but we can send a status update
                await ctx.send("✅ Maziwa Engine is ACTIVE. Check your local dashboard for full details.")
        except:
            await ctx.send("⚠️ Dashboard not found. Is the mission running?")

    @commands.command(name="refresh")
    async def refresh(self, ctx):
        """Force a dashboard refresh."""
        await ctx.send("🔄 Refreshing dashboard...")
        subprocess.run(["python3", "refresh_dashboard.py"])
        await ctx.send("✅ Dashboard refreshed!")

    @commands.command(name="stop")
    async def stop_engine(self, ctx):
        """EMERGENCY STOP."""
        await ctx.send("🛑 EMERGENCY STOP INITIATED.")
        subprocess.run(["pkill", "-f", "agent_manager.py"])
        await ctx.send("💀 Maziwa Engine process terminated.")

def start_bridge():
    token = os.getenv("DISCORD_BOT_TOKEN")
    if not token:
        print("❌ Discord Bridge error: DISCORD_BOT_TOKEN not found in .env")
        return

    bot = DiscordCommandListener()
    bot.run(token)

if __name__ == "__main__":
    start_bridge()
