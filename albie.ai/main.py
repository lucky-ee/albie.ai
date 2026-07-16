import os
import discord
from discord.ext import commands
from dotenv import load_dotenv
from openai import OpenAIError

import memory
import ai

load_dotenv()

DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
ALBIE_OWNER_ID = os.getenv("ALBIE_OWNER_ID")

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

def is_owner(user_id):
    if not ALBIE_OWNER_ID:
        return True
    return str(user_id) == str(ALBIE_OWNER_ID)

async def send_long_message(channel, text):
    if len(text) <= 1900:
        await channel.send(text)
        return
    for i in range(0, len(text), 1900):
        await channel.send(text[i:i + 1900])

@bot.event
async def on_ready():
    print(f"albie.ai is online as {bot.user}")

@bot.event
async def on_message(message):
    # --- DEBUG PRINTS START ---
    print("\n--- NEW MESSAGE DETECTED ---")
    print(f"Author: {message.author} (ID: {message.author.id})")
    print(f"Content: '{message.content}'")
    # --- DEBUG PRINTS END ---

    if message.author == bot.user:
        return
        
    if not is_owner(message.author.id):
        print(f"❌ Blocked: {message.author} is not the owner.")
        return

    print("✅ Passed: Processing message for Albie...")

    content = message.content.strip()
    if not content:
        return

    await bot.process_commands(message)

    if content.startswith("!"):
        return

    if content.lower() in ["plan", "today", "what should i do today"]:
        async with message.channel.typing():
            try:
                notes = memory.get_recent_notes()
                reply = await ai.ask_albie_async("Make my plan for today based on my saved notes.", notes)
                await send_long_message(message.channel, reply)
            except Exception as e:
                await message.channel.send(f"⚠️ Error: {e}")
        return

    # Otherwise, save as a note
    memory.add_note(content)
    
    async with message.channel.typing():
        try:
            notes = memory.get_recent_notes()
            reply = await ai.ask_albie_async("I just added a new note for today. Give me a short updated plan.", notes)
            await send_long_message(message.channel, reply)
        except Exception as e:
            await message.channel.send(f"✅ Note saved, but error generating reply: {e}")

@bot.command(name="plan")
async def plan_command(ctx):
    if not is_owner(ctx.author.id):
        return
    async with ctx.typing():
        try:
            notes = memory.get_recent_notes()
            reply = await ai.ask_albie_async("Make my plan for today based on my saved notes.", notes)
            await send_long_message(ctx.channel, reply)
        except Exception as e:
            await ctx.send(f"⚠️ An error occurred: `{e}`")

@bot.command(name="notes")
async def notes_command(ctx):
    if not is_owner(ctx.author.id):
        return
    notes = memory.get_recent_notes()
    if not notes:
        await ctx.send("You do not have any saved notes yet.")
        return

    text = "**Recent saved notes:**\n\n"
    for note in notes:
        text += f"- {note['date']} {note['time']}: {note['text']}\n"
    await send_long_message(ctx.channel, text)

@bot.command(name="clear")
async def clear_command(ctx):
    if not is_owner(ctx.author.id):
        return
    memory.save_memory({"notes": []})
    await ctx.send("Cleared your saved notes.")

@bot.command(name="helpalbie")
async def helpalbie_command(ctx):
    help_text = """
**albie.ai commands**
`!plan` - Make your plan
`!notes` - Show saved notes
`!clear` - Clear saved notes
`!helpalbie` - Show this help message
"""
    await ctx.send(help_text)

if __name__ == "__main__":
    if not DISCORD_BOT_TOKEN:
        raise ValueError("Missing DISCORD_BOT_TOKEN in .env")
    bot.run(DISCORD_BOT_TOKEN)