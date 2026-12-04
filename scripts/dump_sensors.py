#!/usr/bin/env python3
"""Print what the private UniFi Protect API reports for every sensor with air-quality readings.

Usage: poetry run python scripts/dump_sensors.py <console host> <local Protect user> > sensors.json
Asks for the user's password. Attach the output when reporting a missing or wrong reading.
"""

import asyncio
import getpass
import json
import sys

from uiprotect import ProtectApiClient


async def main(host: str, username: str) -> None:
    client = ProtectApiClient(
        host=host,
        port=443,
        username=username,
        # Prompts on the terminal, not on stdout, which is usually redirected to a file.
        password=getpass.getpass(),
        verify_ssl=False,
        store_sessions=False,
    )
    try:
        sensors = await client.api_request_list("sensors")
    finally:
        await client.close_session()
    print("Sensors: " + ", ".join(f"{s.get('name')} ({s.get('type')})" for s in sensors), file=sys.stderr)
    print(json.dumps([s for s in sensors if "airQuality" in s], indent=2))


if __name__ == "__main__":
    asyncio.run(main(host=sys.argv[1], username=sys.argv[2]))
