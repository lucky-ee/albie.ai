import os
import json

from dotenv import load_dotenv
from anthropic import AsyncAnthropic, APIError

# Load environment variables.
load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
ALBIE_MODEL = os.getenv("ALBIE_MODEL", "claude-sonnet-5")

if not ANTHROPIC_API_KEY:
    raise ValueError("ANTHROPIC_API_KEY is missing from the .env file.")

client = AsyncAnthropic(
    api_key=ANTHROPIC_API_KEY
)


async def ask_albie(user_message, notes):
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
- claim you performed real-world actions
"""

    # Convert lists or dictionaries into readable text.
    if isinstance(notes, str):
        notes_text = notes
    else:
        notes_text = json.dumps(notes, indent=2, default=str)

    try:
        response = await client.messages.create(
            model=ALBIE_MODEL,
            max_tokens=1000,
            system=system_prompt,
            messages=[
                {
                    "role": "user",
                    "content": (
                        f"Here are Hayley's saved notes:\n"
                        f"{notes_text}\n\n"
                        f"Hayley's new message:\n"
                        f"{user_message}"
                    ),
                }
            ],
        )

        answer = "".join(
            block.text
            for block in response.content
            if block.type == "text"
        )

        return answer

    except APIError as error:
        print(f"Anthropic API error: {error}")
        return "I had trouble reaching Claude. Please try again."