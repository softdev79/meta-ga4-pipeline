"""A line that is slow. Every byte arrives MS milliseconds later, in both directions, like a cable to another city.

1 ms: another building (a second availability zone).   100 ms: Mumbai to Virginia, one way.
"""
import asyncio
import os

LATE, TO = float(os.environ.get("MS", "1")) / 1000, os.environ["TO"]


async def carry(reader, writer):
    loop, belt = asyncio.get_running_loop(), asyncio.Queue()

    async def unload():
        while item := await belt.get():
            await asyncio.sleep(item[0] - loop.time())
            writer.write(item[1])
            await writer.drain()

    task = asyncio.create_task(unload())
    try:
        while data := await reader.read(65536):
            belt.put_nowait((loop.time() + LATE, data))
        belt.put_nowait(None)
        await task
    except OSError:
        task.cancel()
    finally:
        writer.close()


async def visitor(reader, writer):
    try:
        there = await asyncio.open_connection(TO, 5432)
    except OSError:
        return writer.close()
    await asyncio.gather(carry(reader, there[1]), carry(there[0], writer), return_exceptions=True)


async def main():
    async with await asyncio.start_server(visitor, "0.0.0.0", 5432) as server:
        await server.serve_forever()


asyncio.run(main())
