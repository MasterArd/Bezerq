# Bezerq
Small discord bot im working on
## Commands:
- any linux command found in `/bin`
- ping (ping the bot)
- grant (grant others than the server owner (must be set in code) access to the commands except grant)
> [!CAUTION]
> SECURITY RISK:
> 
> This bot lets users (if granted) execute commands on the host computer from where the bot is ran from.

## Installation
1. install python and install package `discord` (pip install discord(you may need to set up .venv))
2. clone this repo
3. make discord application
4. give certain access to application
5. generate a token
6. in source code set superuser username (admin)
7. make a file in the same directory as bot.py called `token.txt`
8. ivite bot to your discord
9. activate bot: `python bot.py`
