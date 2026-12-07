from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.profile import Profile

router = APIRouter()

@router.get("/p/{phone}", response_class=HTMLResponse)
def profile_page(phone: str, db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.phone == phone).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>{profile.name} — KØDE Pulse</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body {{
                font-family: -apple-system, BlinkMacSystemFont, sans-serif;
                background: #0a0a0a;
                color: #fff;
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 100vh;
                margin: 0;
            }}
            .container {{ text-align: center; max-width: 420px; padding: 40px 20px; }}
            .card-scene {{ perspective: 1000px; margin-bottom: 40px; }}
            .card {{
                width: 100%;
                height: 240px;
                position: relative;
                transform-style: preserve-3d;
                transition: transform 0.8s cubic-bezier(.4,.2,.2,1);
                cursor: pointer;
            }}
            .card.flipped {{ transform: rotateY(180deg); }}
            .card-face {{
                position: absolute;
                width: 100%;
                height: 100%;
                backface-visibility: hidden;
                border-radius: 18px;
                background: linear-gradient(145deg, #111 0%, #1a1a1a 100%);
                box-shadow: 0 25px 50px rgba(0,0,0,0.5);
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
                padding: 30px;
                box-sizing: border-box;
            }}
            .card-back {{ transform: rotateY(180deg); }}
            .logo {{ font-size: 46px; font-weight: 200; letter-spacing: 10px; }}
            .pulse {{ font-size: 13px; letter-spacing: 7px; color: #888; margin-top: 6px; }}
            .nfc {{ position: absolute; bottom: 18px; right: 18px; font-size: 18px; opacity: 0.6; }}
            .back-content {{ width: 100%; text-align: left; }}
            .back-name {{ font-size: 20px; font-weight: 500; margin-bottom: 4px; }}
            .back-title {{ color: #aaa; font-size: 14px; margin-bottom: 20px; }}
            .back-item {{ font-size: 14px; margin: 8px 0; color: #ddd; }}
            .back-item a {{ color: #fff; text-decoration: none; }}
            h1 {{ font-weight: 300; letter-spacing: 1px; margin: 0 0 8px; }}
            .bio {{ color: #aaa; margin-bottom: 40px; }}
            .btn {{
                display: inline-block;
                background: #fff;
                color: #000;
                padding: 14px 32px;
                border-radius: 30px;
                text-decoration: none;
                font-weight: 500;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="card-scene">
                <div class="card" onclick="this.classList.toggle('flipped')">
                    <div class="card-face card-front">
                        <div class="logo">KØDE</div>
                        <div class="pulse">PULSE</div>
                        <div class="nfc">))))</div>
                    </div>
                    <div class="card-face card-back">
                        <div class="back-content">
                            <div class="back-name">{profile.name}</div>
                            <div class="back-title">{profile.title or ""}{f" · {profile.company}" if profile.company else ""}</div>
                            {f'<div class="back-item"><a href="mailto:{profile.email}">{profile.email}</a></div>' if profile.email else ""}
                            {f'<div class="back-item"><a href="{profile.linkedin}" target="_blank">LinkedIn</a></div>' if profile.linkedin else ""}
                            <div class="back-item"><a href="tel:{profile.phone}">{profile.phone}</a></div>
                        </div>
                    </div>
                </div>
            </div>
            <h1>{profile.name}</h1>
            <div class="bio">{profile.bio or ""}</div>
            <a class="btn" href="sms:{profile.phone}">Text {profile.name}</a>
        </div>
    </body>
    </html>
    """
    return html