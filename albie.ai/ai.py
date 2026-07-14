import os
import json
import asyncio
from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

# Load environment variables here so the API key is ready
load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
ALBIE_MODEL = os.getenv("ALBIE_MODEL", "qwen/qwen-2.5-coder-32b-instruct:free")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)

def ask_albie(user_message, notes):
    system_prompt = """
You are albie.ai, Hayley's private daily planning assistant.

You help organize her day from messages she sends you.

You can:
- save notes
- make a plan
- prioritize school, errands, work, and personal tasks
- respond like a helpful daily assistant

You cannot:
- submit assignments
- delete emails
- message other people
- modify calendars
- claim you did real-world actions
"""

    response = client.chat.completions.create(
        model=ALBIE_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": (
                    f"Recent saved notes:\n{json.dumps(notes, indent=2)}\n\n"
                    f"User message:\n{user_message}"
                ),
            },
        ],
        max_tokens=900,
    )

    return response.choices[0].message.content

async def ask_albie_async(user_message, notes):
    return await asyncio.to_thread(ask_albie, user_message, notes)