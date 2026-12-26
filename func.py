from discord import app_commands, Interaction, TextChannel
from discord.ext.commands import Cog

import db
import lang

class Func(Cog):
    def __init__(self, bot):
        self.bot = bot

    # noinspection bad-argument-type,unresolved-references
    @app_commands.command(name=lang.CMD_SET_CONFIG_NAME, description=lang.CMD_SET_CONFIG_DESC)
    @app_commands.guild_only()
    async def set_config(self, interaction: Interaction, announcement_channel: TextChannel | None = None, timezone_name: str | None = None) -> None:
        db.set_config(interaction.guild.id, announcement_channel.id if announcement_channel is not None else None, timezone_name)

        # We get here to ensure that the values were stored in the database
        config = db.get_config(interaction.guild.id)

        announcement_channel = (interaction.guild.get_channel(config[0]).mention if config[0] is not None else None)
        timezone_name = config[1]

        await interaction.response.send_message(lang.CMD_SET_CONFIG_RESP.format(announcement_channel, timezone_name), ephemeral=True)

    # noinspection bad-argument-type,unresolved-references
    @app_commands.command(name=lang.CMD_GET_CONFIG_NAME,description=lang.CMD_GET_CONFIG_DESC)
    @app_commands.guild_only()
    async def get_config(self, interaction: Interaction) -> None:
        config = db.get_config(interaction.guild.id)

        announcement_channel = interaction.guild.get_channel(config[0]).mention if config[0] is not None else None
        timezone_name = config[1]

        await interaction.response.send_message(lang.CMD_GET_CONFIG_RESP.format(announcement_channel, timezone_name), ephemeral=True)

async def setup(bot) -> None:
    await bot.add_cog(Func(bot))