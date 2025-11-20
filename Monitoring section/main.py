import asyncio
from auth import get_token
from negotiate import negotiate_connection
from websocket_client import run_client


async def main():
    print("🔐 Getting access token...")
    access_token = get_token()

    print("🔗 Negotiating connection token...")
    connection_token = negotiate_connection(access_token)

    print("🚀 Starting WebSocket client...")
    await run_client(access_token, connection_token)


if __name__ == "__main__":
    asyncio.run(main())

