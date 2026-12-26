import os

from discord import Intents, Guild, HTTPException
from discord.ext.commands import Bot
from dotenv import load_dotenv

load_dotenv()

class Client(Bot):
    async def setup_hook(self) -> None:
        await self.load_extension("func")
        await self.tree.sync()

async def copy_guild_icon(guild: Guild) -> None:
    try:
        await guild.me.edit(avatar=await guild.icon.read() if guild.icon else None)
    except HTTPException:
        return

client = Client(command_prefix="!", intents=Intents.all())

@client.event
async def on_guild_join(guild: Guild) -> None:
    await copy_guild_icon(guild)

@client.event
async def on_guild_update(before: Guild, after: Guild) -> None:
    if before.icon != after.icon:
        await copy_guild_icon(after)

@client.event
async def on_ready() -> None:
    for guild in client.guilds:
        await copy_guild_icon(guild)

client.run(os.environ["TOKEN"])