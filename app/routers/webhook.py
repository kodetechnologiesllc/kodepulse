import hmac

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.models.profile import Profile
from app.services.agent import generate_reply
from app.services.messaging import send_message

router = APIRouter()


def _digits(value: str) -> str:
    return "".join(ch for ch in value if ch.isdigit())


@router.post("/webhook")
async def messaging_webhook(request: Request, db: Session = Depends(get_db)):
    if not settings.WEBHOOK_SECRET:
        raise HTTPException(status_code=503, detail="Webhook is not configured")
    sent = request.headers.get("x-webhook-secret", "")
    if not hmac.compare_digest(sent, settings.WEBHOOK_SECRET):
        raise HTTPException(status_code=401, detail="Bad webhook secret")

    data = await request.json()
    from_number = data.get("from")
    message_text = data.get("text") or data.get("body") or ""
    if not from_number or not message_text:
        return {"status": "ignored"}

    clean_from = _digits(from_number)
    profile = None
    if len(clean_from) >= 7:
        for p in db.query(Profile).all():
            clean_phone = _digits(p.phone or "")
            if len(clean_phone) >= 7 and (clean_from.endswith(clean_phone) or clean_phone.endswith(clean_from)):
                profile = p
                break

    if not profile:
        return {"status": "no_profile"}

    reply = await generate_reply(
        profile_name=profile.name,
        profile_title=profile.title or "",
        profile_company=profile.company or "",
        profile_bio=profile.bio or "",
        user_message=message_text,
    )
    await send_message(to=from_number, text=reply)
    return {"status": "ok"}
