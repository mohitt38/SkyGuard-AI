from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.services.hub import hub

router = APIRouter(tags=["stream"])


@router.websocket("/api/v1/stream")
async def stream(ws: WebSocket) -> None:
    await hub.connect(ws)
    try:
        await ws.send_json(
            {
                "type": "hello",
                "payload": {"mode": "Simulated Real-Time Stream", "service": "skyguard-ai"},
            }
        )
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        await hub.disconnect(ws)
    except Exception:
        await hub.disconnect(ws)
