import json
import asyncio
import websockets
from utils import EXT, make_invocation
from data_handler import (
    handle_view_execution,
    handle_view_log,
    merge_execution_logs
)

all_exec = None
all_logs = None


async def run_client(access_token, connection_token):

    websocket_url = (
        "wss://us01governor.futuredge.com/api/myhub"
        f"?Machine=WebClient&Key=random&id={connection_token}"
        f"&access_token={access_token.replace('Bearer ', '')}"
    )

    print("🔌 Connecting WebSocket...")
    print(websocket_url)

    async with websockets.connect(websocket_url) as ws:
        print("✔ WebSocket connected")
        print("🤝 Sending SignalR handshake...")

        await ws.send(json.dumps({"protocol": "json", "version": 1}) + EXT)
        await asyncio.sleep(0.1)

        await ws.send(make_invocation("ViewExecution", "1", [0, 10, None]))

        print("👂 Listening for messages...")

        global all_exec, all_logs

        while True:
            raw = await ws.recv()
            frames = [f for f in raw.split(EXT) if f.strip()]

            for frame in frames:
                try:
                    msg = json.loads(frame)

                    # Type 6 = ping
                    if msg.get("type") == 6:
                        continue

                    target = msg.get("target", "").lower()

                    # ---------------------------------------------------
                    #                     EXECUTIONS
                    # ---------------------------------------------------
                    if msg.get("type") == 1 and target == "viewexecution":
                        data = msg["arguments"][0]["Data"]

                        df_exec, all_exec, faulted = handle_view_execution(data, all_exec)

                        print(f"📌 EXECUTION rows received: {len(df_exec)}")
                        print(f"❗ Faulted rows found: {len(faulted)}")

                        # Directly save for testing
                        df_exec.to_excel("executions_test.xlsx", index=False)
                        print("💾 Saved: executions_test.xlsx")

                        # Fetch logs for each faulted run
                        for exc_id in faulted["executionid"].unique():
                            print(f"🔍 Fetching LOGS for executionid = {exc_id}")

                            await ws.send(make_invocation(
                                "ViewLogExecution",
                                "37",
                                [exc_id, 0, 10, 19, 11, 2025, ""]
                            ))

                    # ---------------------------------------------------
                    #                     LOGS
                    # ---------------------------------------------------
                    elif msg.get("type") == 1 and target == "viewlogexecution":
                        data = msg["arguments"][0]["Data"]

                        df_log, all_logs = handle_view_log(data, all_logs)
                        print(f"📝 LOG rows received: {len(df_log)}")
                        # Directly save for testing
                        df_log.to_excel("logs_test.xlsx", index=False)
                        print("💾 Saved: logs_test.xlsx")


                        if len(df_log) > 0:
                            exc_id = df_log.iloc[0]["executionid"]

                            print(f"🔗 Merging logs only for executionid = {exc_id}")

                            merged_df = merge_execution_logs(
                                all_exec[all_exec["executionid"] == exc_id],
                                all_logs[all_logs["executionid"] == exc_id]
                            )

                            print("\n🟩 MERGED DATA (Only Matching executionid):")
                            print(merged_df)

                            # Directly save merged data
                            merged_df.to_excel(f"merged_{exc_id}_test.xlsx", index=False)
                            print(f"💾 Saved: merged_{exc_id}_test.xlsx")

                    else:
                        print("📨 OTHER:", msg)

                except Exception as e:
                    print("⚠ Non-JSON frame:", frame, "Error:", e)
