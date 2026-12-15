"""Integration test: run in an isolated Xvfb desktop, not a user's terminal."""
import asyncio
import json
import os
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check():
    params = StdioServerParameters(command=sys.executable, args=["server.py"], env=dict(os.environ))
    async with stdio_client(params) as (read, write), ClientSession(read, write) as client:
        await client.initialize()
        tools = (await client.list_tools()).tools
        assert {t.name for t in tools} == {"read_terminal", "last_command", "list_terminals"}
        assert all(t.annotations.readOnlyHint for t in tools)

        async def call(name, **args):
            result = await client.call_tool(name, args)
            assert not result.isError, result.content[0].text
            return result.content[0].text

        async with asyncio.timeout(30):
            while True:
                listing = json.loads(await call("list_terminals"))
                target = next((p for p in listing if p["app"] == "Xfce Terminal"), None)
                if target and target["characters"] > 0:
                    break
                await asyncio.sleep(0.3)
        args = {"terminal_id": target["id"]}
        assert "termsight-ok" in await call("read_terminal", **args)
        last = json.loads(await call("last_command", **args))
        assert last["command"] == "echo termsight-ok" and last["output"] == "termsight-ok", last
        assert last["prompt_returned"]


async def main():
    proc = await asyncio.create_subprocess_exec(
        "xfce4-terminal", "--disable-server", "-x", "sh", "-c",
        r"""printf 'test@ci:~$ echo termsight-ok\ntermsight-ok\ntest@ci:~$ '; read -r line""",
    )
    try:
        await check()
    finally:
        if proc.returncode is None:
            proc.terminate()
        await proc.wait()


if __name__ == "__main__":
    asyncio.run(main())
