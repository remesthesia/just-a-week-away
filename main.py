import os
from zoneinfo import ZoneInfo

import dateparser
import discord
from discord import app_commands, TextStyle, Interaction, ButtonStyle, EventStatus
from discord._types import ClientT
from discord.ext import commands
from discord.ext.commands import bot
from discord.ui import TextInput
from dotenv import load_dotenv

import db

load_dotenv()

class Client(commands.Bot):
    async def on_raw_reaction_add(self, payload: discord.RawReactionActionEvent):
        print(payload.guild_id)
        print(payload.message_id)
        if not db.get_announcement(payload.guild_id) == payload.message_id:
            return

        if self.get_guild(payload.guild_id).get_scheduled_event(db.get_event(payload.guild_id)).status is not EventStatus.scheduled:
            return

        if db.get_participant(payload.guild_id, payload.user_id) is None:
            message = await Client.get_user(self, payload.user_id).send("I want your body")
            db.set_participant_message(payload.guild_id, payload.user_id, message.id)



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
            if db.get_event(interaction.guild.id) is not    None:
                await interaction.response.send_message(
                    "An event has alreay started",
                    ephemeral=True
                )
                return

            announcement_channel = db.get_announcement_channel(interaction.guild.id)
            timezone = db.get_timezone(interaction.guild.id)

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

            modal = AnnouncementModal(announcement_channel, f"{name} Announcement")
            await interaction.response.send_modal(modal)

            if await modal.wait():
                return

            if not modal.success:
                return

            message = await interaction.guild.get_channel(announcement_channel).send(modal.announcement_text)
            db.set_announcement(interaction.guild.id, interaction.channel.id, message.id)

            event = await interaction.guild.create_scheduled_event(
                name=name,
                start_time=parsed_start_time.astimezone(ZoneInfo(timezone)),
                end_time=parsed_end_time.astimezone(ZoneInfo(timezone)),
                entity_type=discord.EntityType.external,
                privacy_level=discord.PrivacyLevel.guild_only,
                location=f"Placeholder"
            )
            db.set_event(interaction.guild.id, event.id)

        print(self.user.name)
        for guild in self.guilds:
            announcement = db.get_announcement(guild.id)
            if announcement is None or announcement[0] is None:
                continue

            if guild.get_scheduled_event(db.get_event(guild.id)).status is not EventStatus.scheduled:
                continue

            message = await guild.get_channel(announcement[0]).get_partial_message(announcement[1]).fetch()
            for reaction in message.reactions:
                users = [user async for user in reaction.users()]
                for user in users:
                    if db.get_participant(guild.id, user.id) is None:
                        message = await user.send("All replies to this dm will be sent to your gifter")
                        db.set_participant_message(guild.id, user.id, message.id)

        print("Done")

        await self.tree.sync()





class AnnouncementModal(discord.ui.Modal):
    announcement_text = TextInput(label="Announcement", style=TextStyle.paragraph, max_length=4000)

    def __init__(self, channel, title: str):
        super().__init__(title=title)
        self.channel = channel

    async def on_submit(self, interaction: Interaction):
        view = SubmitView()
        await interaction.response.send_message(self.announcement_text, ephemeral=True, view=view)
        if await view.wait():
            return

        self.success = view.success

class SubmitView(discord.ui.View):
    def __init__(self):
        super().__init__()

    @discord.ui.button(label="Submit", style=ButtonStyle.success)
    async def submit(self, interaction: discord.Interaction, button: discord.ui.Button):

        self.success = True
        self.stop()
        await interaction.response.edit_message(content="Done.", view=None)

    @discord.ui.button(label="Cancel", style=ButtonStyle.secondary)
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.stop()
        self.success = False
        await interaction.response.edit_message(content="Cancelled.", view=None)

Client(command_prefix="!", intents=discord.Intents.all()).run(os.environ["TOKEN"])