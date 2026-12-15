from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.profile import Profile

router = APIRouter()

@router.get("/my-card", response_class=HTMLResponse)
def my_card(request: Request, db: Session = Depends(get_db)):
    user_id = request.cookies.get("user_id")
    if not user_id:
        return RedirectResponse(url="/auth/login", status_code=303)

    try:
        user = db.query(Profile).filter(Profile.id == int(user_id)).first()
    except:
        return RedirectResponse(url="/auth/login", status_code=303)

    if not user:
        return RedirectResponse(url="/auth/login", status_code=303)

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>My Card — KODE Pulse</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, sans-serif; background: #000; color: #fff; display: flex; justify-content: center; align-items: center; min-height: 100vh; margin: 0; }}
            .card {{ width: 100%; max-width: 360px; padding: 40px 24px; text-align: center; }}
            h1 {{ font-weight: 200; letter-spacing: 2px; margin-bottom: 16px; }}
            p {{ color: #aaa; margin: 8px 0; }}
            a {{ color: #fff; text-decoration: none; }}
        </style>
    </head>
    <body>
        <div class="card">
            <h1>{user.name or "Your Card"}</h1>
            <p>{user.email or ""}</p>
            <p>{user.phone or ""}</p>
            <br><br>
            <a href="/auth/login">Log out</a>
        </div>
    </body>
    </html>
    """