from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.profile import Profile

router = APIRouter()

# ------------------- MY CARD -------------------
@router.get("/my-card", response_class=HTMLResponse)
def my_card(db: Session = Depends(get_db)):
    # Temporary: hardcode the email until sessions are added
    user = db.query(Profile).filter(Profile.email == "kodetechnologiesllc@yahoo.com").first()

    if not user:
        return RedirectResponse(url="/auth/login", status_code=303)

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>My Card — KODE Pulse</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, sans-serif; background: #000; color: #fff; margin: 0; padding: 40px 20px; }}
            .card {{ max-width: 380px; margin: 0 auto; background: #111; border-radius: 20px; padding: 40px 24px; text-align: center; border: 1px solid #222; }}
            .name {{ font-size: 28px; font-weight: 300; letter-spacing: 1px; margin-bottom: 6px; }}
            .title {{ color: #aaa; font-size: 16px; margin-bottom: 4px; }}
            .company {{ color: #888; font-size: 15px; margin-bottom: 16px; }}
            .bio {{ color: #ccc; font-size: 15px; line-height: 1.5; margin: 20px 0; }}
            .socials {{ color: #aaa; font-size: 14px; margin-top: 16px; }}
            .edit-btn {{ display: inline-block; margin-top: 30px; padding: 12px 24px; background: #fff; color: #000; text-decoration: none; border-radius: 8px; font-weight: 500; }}
        </style>
    </head>
    <body>
        <div class="card">
            <div class="name">{user.name or ""}</div>
            <div class="title">{user.title or ""}</div>
            <div class="company">{user.company or ""}</div>
            <div class="bio">{user.bio or ""}</div>
            <div class="socials">{user.socials or ""}</div>
            <a href="/edit-card" class="edit-btn">Edit Card</a>
        </div>
    </body>
    </html>
    """

# ------------------- EDIT CARD -------------------
@router.get("/edit-card", response_class=HTMLResponse)
def edit_card_page(db: Session = Depends(get_db)):
    user = db.query(Profile).filter(Profile.email == "kodetechnologiesllc@yahoo.com").first()
    if not user:
        return RedirectResponse(url="/auth/login", status_code=303)

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Edit Card — KODE Pulse</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, sans-serif; background: #000; color: #fff; display: flex; justify-content: center; align-items: center; min-height: 100vh; margin: 0; }}
            .box {{ width: 100%; max-width: 380px; padding: 40px 24px; }}
            h1 {{ font-weight: 200; letter-spacing: 2px; text-align: center; margin-bottom: 32px; }}
            input, textarea {{ width: 100%; padding: 14px; margin-bottom: 16px; background: #111; border: 1px solid #333; color: #fff; border-radius: 8px; box-sizing: border-box; font-size: 16px; font-family: inherit; }}
            textarea {{ height: 100px; resize: vertical; }}
            button {{ width: 100%; padding: 14px; background: #fff; color: #000; border: none; border-radius: 8px; font-weight: 500; font-size: 16px; cursor: pointer; }}
        </style>
    </head>
    <body>
        <div class="box">
            <h1>EDIT CARD</h1>
            <form method="post" action="/update-card">
                <input type="text" name="name" placeholder="Name" value="{user.name or ''}">
                <input type="text" name="title" placeholder="Title" value="{user.title or ''}">
                <input type="text" name="company" placeholder="Company" value="{user.company or ''}">
                <textarea name="bio" placeholder="Bio">{user.bio or ''}</textarea>
                <input type="text" name="socials" placeholder="Socials (Instagram, LinkedIn, etc.)" value="{user.socials or ''}">
                <button type="submit">Save Card</button>
            </form>
        </div>
    </body>
    </html>
    """

@router.post("/update-card")
def update_card(
    name: str = Form(None),
    title: str = Form(None),
    company: str = Form(None),
    bio: str = Form(None),
    socials: str = Form(None),
    db: Session = Depends(get_db)
):
    user = db.query(Profile).filter(Profile.email == "kodetechnologiesllc@yahoo.com").first()
    if not user:
        return RedirectResponse(url="/auth/login", status_code=303)

    if name is not None:
        user.name = name
    if title is not None:
        user.title = title
    if company is not None:
        user.company = company
    if bio is not None:
        user.bio = bio
    if socials is not None:
        user.socials = socials

    db.commit()
    return RedirectResponse(url="/my-card", status_code=303)