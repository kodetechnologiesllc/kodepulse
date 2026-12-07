from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.profile import Profile
from app.services.agent import generate_reply
from app.services.messaging import send_message

router = APIRouter()

@router.post("/webhook")
async def messaging_webhook(request: Request, db: Session = Depends(get_db)):
    data = await request.json()

    from_number = data.get("from")
    message_text = data.get("text") or data.get("body") or ""

    if not from_number or not message_text:
        return {"status": "ignored"}

    # For testing: grab the first profile
    profile = db.query(Profile).first()
    if not profile:
        return {"status": "no_profile"}

    reply = await generate_reply(profile.name, profile.bio or "", message_text)
    await send_message(to=from_number, text=reply)

    return {"status": "ok", "reply": reply}