
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.user import User
from app.auth.security import verify_access_token
from app.services.websocket_manager import manager

router = APIRouter(tags=["WebSocket"])


@router.websocket("/api/ws/dashboard")
async def dashboard_websocket(
    websocket: WebSocket,
    token: str
):
    # Validate JWT
    payload = verify_access_token(token)

    if not payload or not payload.get("sub"):
        await websocket.close(code=1008, reason="Invalid token")
        return

    # Validate user and approval status
    db: Session = SessionLocal()

    try:
        user_id = int(payload["sub"])
        user = db.query(User).filter(User.id == user_id).first()

        if not user or user.approval_status != "Approved":
            await websocket.close(
                code=1008,
                reason="User not approved"
            )
            return

        await manager.connect(websocket)

        try:
            while True:
                # Keep the connection alive
                await websocket.receive_text()

        except WebSocketDisconnect:
            manager.disconnect(websocket)

    except (ValueError, TypeError):
        await websocket.close(code=1008, reason="Invalid user")

    finally:
        db.close()
