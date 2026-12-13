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

    # Match by phone number (strip non-digits for loose matching)
    clean_from = "".join(filter(str.isdigit, from_number))
    profile = None
    for p in db.query(Profile).all():
        if p.phone:
            clean_phone = "".join(filter(str.isdigit, p.phone))
            if clean_from.endswith(clean_phone) or clean_phone.endswith(clean_from):
                profile = p
                break

    # Fallback to first profile if no match (for testing)
    if not profile:
        profile = db.query(Profile).first()

    if not profile:
        return {"status": "no_profile"}

    reply = await generate_reply(
        profile_name=profile.name,
        profile_title=profile.title or "",
        profile_company=profile.company or "",
        profile_bio=profile.bio or "",
        user_message=message_text
    )
    await send_message(to=from_number, text=reply)

    return {"status": "ok", "reply": reply, "matched_profile": profile.name}