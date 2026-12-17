import asyncio
from visual import play_game

async def main():
    await play_game("alphabeta", "human")

asyncio.run(main())