import os
import dateparser
import discord
from discord import app_commands, TextStyle, Interaction, ButtonStyle
from discord._types import ClientT
from discord.ext import commands
from discord.ui import TextInput
from dotenv import load_dotenv

import db

load_dotenv()

class Client(commands.Bot):
    async def on_ready(self):
        @self.tree.command(name="configure")
        async def configure(interaction: discord.Interaction, announcement_channel: discord.TextChannel, timezone: str):
            if timezone not in db.VALID_TIMEZONES:
                await interaction.response.send_message(f"`{timezone}` isn't a valid timezone. Choose one from suggestions.", ephemeral=True)
                return

            db.set_announcement_channel(interaction.guild.id, announcement_channel.id)
            db.set_timezone(interaction.guild.id, timezone)

            await interaction.response.send_message(f"Set announcement channel to {announcement_channel.mention} \nSet timezone to `{timezone}`", ephemeral=True)

        @configure.autocomplete("timezone")
        async def timezone_autocomplete(interaction: discord.Interaction, timezone: str):
            query = timezone.replace(" ", "_").lower()
            return [
                app_commands.Choice(name=entry, value=entry) for entry in db.VALID_TIMEZONES if query in entry.lower()
            ][:25]

        @self.tree.command(name="start_event")
        async def start_event(interaction: discord.Interaction, name: str, start_date: str, end_date: str):
            announcement_channel = db.get_announcement_channel(interaction.guild_id)
            timezone = db.get_timezone(interaction.guild_id)

            if announcement_channel is None or timezone is None:
                await interaction.response.send_message("should replace thi with unconfigued text", ephemeral=True)
                return

            parsed_start_time = dateparser.parse(start_date)
            parsed_end_time = dateparser.parse(end_date)

            if parsed_start_time is None:
                await interaction.response.send_message("bad start time",ephemeral=True)
                return

            if parsed_end_time is None:
                await interaction.response.send_message("bad end time",ephemeral=True)
                return

            if parsed_start_time.date() > parsed_end_time.date():
                await interaction.response.send_message("start cant be before end",ephemeral=True)
                return


            await interaction.response.send_modal(AnnouncementModal(announcement_channel, f"{name} Announcement"))

        await self.tree.sync()

class AnnouncementModal(discord.ui.Modal):
    announcement_text = TextInput(label="Announcement", style=TextStyle.paragraph, max_length=4000)

    def __init__(self, channel, title: str):
        super().__init__(title=title)
        self.channel = channel

    async def on_submit(self, interaction: Interaction):
        await interaction.response.send_message(self.announcement_text, ephemeral=True, view=SubmitView())

class SubmitView(discord.ui.View):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    @discord.ui.button(label="Submit", style=ButtonStyle.success)
    async def submit(self, interaction: discord.Interaction, button: discord.ui.Button):
        # TODO: idk
        await interaction.response.send_message("done", ephemeral=True)

    @discord.ui.button(label="Cancel", style=ButtonStyle.secondary)
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.stop()
        await interaction.response.edit_message(content="Cancelled.", view=None)

Client(command_prefix="!", intents=discord.Intents.all()).run(os.environ["TOKEN"])