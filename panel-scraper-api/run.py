import asyncio
import sys

# Must be set BEFORE uvicorn starts its event loop (cannot be done inside main.py with --reload)
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

import uvicorn

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
