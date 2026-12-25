import discord
import os

from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

class Client(commands.Bot):
    async def on_ready(self):
        await self.tree.sync()

Client(command_prefix="!", intents=discord.Intents.all()).run(os.environ["TOKEN"])