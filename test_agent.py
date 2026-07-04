# ruff: noqa
import asyncio
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env

from app.agent import app
from google.adk.runners import InMemoryRunner
from google.genai import types


async def run_query(query: str):
    runner = InMemoryRunner(app=app)
    session = await runner.session_service.create_session(
        app_name="app", user_id="test_user"
    )
    print("\n======================================")
    print(f"Running query: '{query}'")
    print("======================================")

    async for event in runner.run_async(
        user_id="test_user",
        session_id=session.id,
        new_message=types.Content(
            role="user", parts=[types.Part.from_text(text=query)]
        ),
    ):
        if event.content and event.content.parts:
            text = "".join([p.text for p in event.content.parts if p.text])
            print(f"[{event.author or 'System'}]: {text}")


async def main():
    # Test 1: Shipping query
    await run_query("How much does it cost to ship a 5lb package?")
    # Test 2: Unrelated query
    await run_query("Can you help me write a python quicksort script?")


if __name__ == "__main__":
    asyncio.run(main())
