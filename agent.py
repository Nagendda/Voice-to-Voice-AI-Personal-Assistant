import os
import asyncio
from dotenv import load_dotenv
from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions
from prompt import AGENT_INSTRUCTION, AGENT_RESPONSE
from skills import open_app, search_google
from memory import Memory
from livekit.plugins import (
    google,
    noise_cancellation,
)

# Load environment variables
load_dotenv(".env.local")

# Global memory
memory = Memory(max_history=15)


class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(instructions=AGENT_INSTRUCTION)

    async def on_user_message(self, message: str, ctx: agents.JobContext):
        """Custom handler for user commands"""
        text = message.lower()

        # Save user input to memory
        memory.add("user", text)

        if text.startswith("open "):
            app_name = text.replace("open ", "")
            response = open_app(app_name)

        elif text.startswith("search "):
            query = text.replace("search ", "")
            response = search_google(query)

        else:
            # Use history for context
            context = memory.get_context()
            response = (
                f"மச்சி, நீ முன்னாடி சொன்னது:\n{context}\n\n"
                f"அதுக்கு சேர்த்து சொல்றேன் → {text}"
            )

        # Save AI reply to memory
        memory.add("ai", response)

        # Send response back
        await ctx.send_message(response)


# --- LiveKit Entry ---
async def entrypoint(ctx: agents.JobContext):
    session = AgentSession(
        llm=google.beta.realtime.RealtimeModel(
            model="gemini-2.0-flash-exp",
            voice="Kore",
            temperature=0.8,
            instructions=AGENT_RESPONSE,
            api_key=os.getenv("GOOGLE_API_KEY"),
        )
    )

    await session.start(
        room=ctx.room,
        agent=Assistant(),
        room_input_options=RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC(),
        ),
    )

    await session.generate_reply(
        instructions="Greet the user and offer your assistance."
    )


# --- Local Test Entry (no LiveKit) ---
async def entrypoint_local():
    print("⚡ Running in LOCAL TEST MODE (no LiveKit room)")

    session = AgentSession(
        llm=google.beta.realtime.RealtimeModel(
            model="gemini-2.0-flash-exp",
            voice="Kore",
            temperature=0.8,
            instructions=AGENT_RESPONSE,
            api_key=os.getenv("GOOGLE_API_KEY"),
        )
    )

    await session.start(
        room=None,  # no LiveKit room
        agent=Assistant(),
    )

    await session.generate_reply(
        instructions="Local mode: Hello! Jarvis is running 🚀"
    )


if __name__ == "__main__":
    # If running via LiveKit CLI
    if os.environ.get("LIVEKIT_URL"):
        try:
            agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))
        except Exception as e:
            print(f"❌ LiveKit run failed: {e}")
            print("👉 Falling back to LOCAL TEST MODE...")
            asyncio.run(entrypoint_local())
    else:
        # Run locally if no LIVEKIT_URL
        asyncio.run(entrypoint_local())
