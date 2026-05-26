import os
import discord
import subprocess
from discord.ext import commands

# --- Configuration & Token ---
SUPERUSER_NAME = "SETTHISBEFORERUNNING"  # Your exact Discord username
ALLOWED_USERS_FILE = "allowed_users.txt"

try:
    with open("token.txt", "r") as file:
        TOKEN = file.read().strip()
except FileNotFoundError:
    print("Error: The file 'token.txt' was not found.")
    exit(1)
# ------------------------------

intents = discord.Intents.default()
intents.message_content = True
intents.members = True  # Added so the bot can properly read user profiles/mentions

bot = commands.Bot(command_prefix=">", intents=intents)

# --- Permission Helper Functions ---
def load_allowed_users():
    """Loads allowed user IDs from the text file."""
    if not os.path.exists(ALLOWED_USERS_FILE):
        return set()
    with open(ALLOWED_USERS_FILE, "r") as f:
        # Read lines, strip whitespace, and convert to integers
        return {int(line.strip()) for line in f if line.strip().isdigit()}

def save_allowed_user(user_id: int):
    """Saves a newly allowed user ID to the text file."""
    allowed = load_allowed_users()
    if user_id not in allowed:
        with open(ALLOWED_USERS_FILE, "a") as f:
            f.write(f"{user_id}\n")

def is_allowed():
    """Custom check to verify if a user has permission to use basic commands."""
    async def predicate(ctx):
        # The superuser ALWAYS has access
        if str(ctx.author) == SUPERUSER_NAME or ctx.author.name == SUPERUSER_NAME:
            return True
        # Otherwise, check if their unique Discord ID is in the allowed file
        allowed_ids = load_allowed_users()
        if ctx.author.id in allowed_ids:
            return True
        
        await ctx.send("❌ You do not have permission to use this bot.")
        return False
    return commands.check(predicate)

def is_superuser():
    """Custom check that ONLY allows set superuser user."""
    async def predicate(ctx):
        if str(ctx.author) == SUPERUSER_NAME or ctx.author.name == SUPERUSER_NAME:
            return True
        await ctx.send("⛔ Only the bot superuser <YOURNAME> can use this command.")
        return False
    return commands.check(predicate)
# -----------------------------------

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

# --- SUPERUSER ONLY COMMAND ---
@bot.command()
@is_superuser()
async def grant(ctx, member: discord.Member):
    """Grants a user access to the bot's commands. Only superuser can run this."""
    save_allowed_user(member.id)
    await ctx.send(f"✅ Granted bot permissions to {member.mention}. They can now use all commands except `!grant`.")

# --- ALLOWED USERS COMMANDS (Protected by @is_allowed()) ---
@bot.command()
@is_allowed()
async def ping(ctx):
    await ctx.send("pong")

@bot.command()
@is_allowed()
async def ls(ctx):
    curr_dir = os.getcwd()
    await ctx.send(f"Current directory: `{curr_dir}`")

@bot.command()
@is_allowed()
async def cd(ctx, *, path: str = None):
    try:
        if path is None:
            path = os.path.expanduser("~")
        os.chdir(path)
        new_dir = os.getcwd()
        await ctx.send(f"Changed directory to: `{new_dir}`")
    except Exception as e:
        await ctx.send(f"Error: {e}")

@bot.command(name="exec")
@is_allowed()
async def execute_command(ctx, *, command: str):
    """Executes any shell command and returns the output."""
    async with ctx.typing():
        try:
            result = subprocess.run(
                command, 
                shell=True, 
                capture_output=True, 
                text=True, 
                timeout=30
            )
            output = result.stdout if result.stdout else ""
            error = result.stderr if result.stderr else ""
            response = output + error
            
            if not response.strip():
                await ctx.send("Command executed successfully with no output.")
                return

            if len(response) > 1900:
                response = response[:1900] + "\n... [Output truncated]"
                
            await ctx.send(f"```\n{response}\n```")
        except subprocess.TimeoutExpired:
            await ctx.send("Error: Command timed out.")
        except Exception as e:
            await ctx.send(f"An unexpected error occurred: {e}")

@bot.command()
@is_allowed()
async def clearchat(ctx, amount: int = 100):
    """Purges messages from the current channel."""
    deleted = await ctx.channel.purge(limit=amount + 1)
    confirm_msg = await ctx.send(f"🧹 Cleared {len(deleted) - 1} messages.")
    await confirm_msg.delete(delay=3)

bot.run(TOKEN)
