from fastapi import WebSocket
import jwt

# Assuming SECRET is defined elsewhere, e.g., from config
SECRET = "your-secret-key"  # Replace with actual secret

# Assuming manager is defined elsewhere
# manager = ConnectionManager()

@app.websocket("/ws/mainframe/{user_id}")
async def mainframe_final_link(websocket: WebSocket, user_id: int, token: str):
    try:
        # Decode and verify the token
        payload = jwt.decode(token, SECRET, algorithms=["HS256"])

        # Verify user ID matches token
        if payload["user_id"] != user_id:
            await websocket.close(code=1008)  # Policy Violation
            return

        # Accept the connection
        await manager.connect(websocket, user_id)

        # Identify connection tier
        role = payload.get("role", "standard")
        if role == "trusting_partner_viewer":
            await websocket.send_json({
                "type": "SYSTEM_NOTICE",
                "status": "READ-ONLY TELEMETRY LINK ESTABLISHED",
                "clearance": "OBSERVER"
            })

    except jwt.ExpiredSignatureError:
        await websocket.close(code=1008)  # Token Expired
        return

    # ... proceed with pubsub loop ...