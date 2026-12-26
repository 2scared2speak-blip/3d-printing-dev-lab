"""Lesson 17 - Doing several things at once with asyncio: watch two printers, give up on time."""
import asyncio


async def read(name, delay):
    await asyncio.sleep(delay)              # stands in for waiting on the network
    return f"{name}: 48 %"


async def main():
    for name, delay in (("K2", 0.1), ("sleepy printer", 5)):
        try:
            async with asyncio.timeout(0.5):
                print(await read(name, delay))
        except TimeoutError:
            print(f"{name}: no answer, trying again later")
    both = await asyncio.gather(read("K2", 0.1), read("K2 two", 0.1))
    print("Together:", both)


asyncio.run(main())
