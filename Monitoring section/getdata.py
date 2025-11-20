import asyncio
import json
import requests
import websockets

# FULL JWT TOKEN

# access_token = "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6IjM1YjU0NDBkLTk5NDUtNDk2Ny1iNDEzLTFjZWQ2MDZkOTg0MiIsIm5iZiI6MTc2MzQ0MDU3NiwiZXhwIjoxNzY0MDQ1Mzc2LCJpYXQiOjE3NjM0NDA1NzZ9.GXTs_XevfcriEmxIL22FgWmWIunM3PEWRn8xqHHzhJs"

def getToken():
    loginUrl= "https://us01governor.futuredge.com/api/api/login"
    loginBody={
        "loginType":"RiYSAGovernor",
        "loginuser":"admin",
        "pass": "FutureEdge@123",
        "tenant": "default"
    }
    login = requests.post(loginUrl, json=loginBody)
    login.raise_for_status()
    data = login.json()
    print("✔ loginUrl Response:")
    print(json.dumps(data, indent=2))
    return "Bearer "+data["token"]

access_token = getToken()

negotiate_url = (
    "https://us01governor.futuredge.com/api/myhub/negotiate"
    "?Machine=WebClient&Key=random&negotiateVersion=1"
)

EXT = "\x1e"

# NEGOTIATE (HTTP POST)
def negotiate_connection():
    headers = {
        "Authorization": access_token,
        "Accept": "*/*",
        "Content-Type": "text/plain;charset=UTF-8",
        "X-Requested-With": "XMLHttpRequest",
        "x-signalr-user-agent": "Microsoft SignalR/5.0 (5.0.17; Python)",
        "cache-control": "max-age=0"
    }

    print("➡ Sending negotiate POST...")

    r = requests.post(negotiate_url, headers=headers, data="")
    r.raise_for_status()

    data = r.json()
    print("✔ Negotiate Response:")
    print(json.dumps(data, indent=2))

    return data["connectionToken"]


# SEND INVOCATION MESSAGE
def make_invocation(target, invocation_id, args):
    return json.dumps({
        "type": 1,
        "target": target,
        "invocationId": str(invocation_id),
        "arguments": args
    }) + EXT



async def run_client():
    connection_token = negotiate_connection()

    websocket_url = (
        "wss://us01governor.futuredge.com/api/myhub"
        f"?Machine=WebClient&Key=random&id={connection_token}"
        f"&access_token={access_token.replace('Bearer ', '')}"
    )

    print(" Connecting WebSocket:")
    print(websocket_url)

    async with websockets.connect(websocket_url) as ws:
        print(" WebSocket connected")
        print(" Sending SignalR handshake...")

        # Send handshake
        await ws.send(json.dumps({"protocol": "json", "version": 1}) + EXT)

        await asyncio.sleep(0.1)

        # await ws.send(make_invocation("ViewTimeZone", "1", []))

        # await asyncio.sleep(6)

        await ws.send(make_invocation("ViewExecution", "2", [0, 10, None]))
        
    
     
        print(" Listening for messages...")

        while True:
            raw = await ws.recv()
            print(" RAW:", raw)

            frames = [f for f in raw.split(EXT) if f.strip() != ""]
            print("frame:s",type(frames))
            
            for frame in frames:
                try:
                    msg = json.loads(frame)

                    # Keepalive
                    if msg.get("type") == 6:
                        continue
                
                    print("✔ Parsed:", msg)

                    # Detect ViewExecution response
                    if msg.get("type") == 1 and msg.get("target", "").lower() == "viewexecution":
                        data=msg["arguments"][0]["Data"]
                        print(" VIEW EXECUTION DATA:")
                        for r in data:
                            print(r)
                            
                except Exception as e:
                    print(" Non-JSON frame:", frame, "Error:", e)
        
            
             
        


if __name__ == "__main__":
    asyncio.run(run_client())
