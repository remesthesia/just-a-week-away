from discord.ext.commands import Cog

class Func(Cog):
    def __init__(self, bot):
        self.bot = bot

async def setup(bot) -> None:
    await bot.add_cog(Func(bot))