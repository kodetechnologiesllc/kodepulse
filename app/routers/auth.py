from fastapi import APIRouter, Depends, HTTPException, Response, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.profile import Profile
import hashlib
import secrets

router = APIRouter()

def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    hashed = hashlib.sha256((salt + password).encode()).hexdigest()
    return f"{salt}:{hashed}"

def verify_password(password: str, stored: str) -> bool:
    if not stored or ":" not in stored:
        return False
    salt, hashed = stored.split(":", 1)
    return hashlib.sha256((salt + password).encode()).hexdigest() == hashed

@router.get("/login", response_class=HTMLResponse)
def login_page():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Login — KODE Pulse</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; background: #000; color: #fff; display: flex; justify-content: center; align-items: center; min-height: 100vh; margin: 0; }
            .box { width: 100%; max-width: 360px; padding: 40px 24px; }
            h1 { font-weight: 200; letter-spacing: 2px; text-align: center; margin-bottom: 32px; }
            input { width: 100%; padding: 14px; margin-bottom: 16px; background: #111; border: 1px solid #333; color: #fff; border-radius: 8px; box-sizing: border-box; font-size: 16px; }
            button { width: 100%; padding: 14px; background: #fff; color: #000; border: none; border-radius: 8px; font-weight: 500; font-size: 16px; cursor: pointer; }
            .link { text-align: center; margin-top: 20px; color: #888; font-size: 14px; }
            a { color: #fff; }
        </style>
    </head>
    <body>
        <div class="box">
            <h1>KODE PULSE</h1>
            <form method="post" action="/auth/login">
                <input type="email" name="email" placeholder="Email" required>
                <input type="password" name="password" placeholder="Password" required>
                <button type="submit">Log In</button>
            </form>
            <div class="link">No account? <a href="/auth/register">Create one</a></div>
        </div>
    </body>
    </html>
    """

@router.get("/register", response_class=HTMLResponse)
def register_page():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Create Account — KODE Pulse</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; background: #000; color: #fff; display: flex; justify-content: center; align-items: center; min-height: 100vh; margin: 0; }
            .box { width: 100%; max-width: 360px; padding: 40px 24px; }
            h1 { font-weight: 200; letter-spacing: 2px; text-align: center; margin-bottom: 32px; }
            input { width: 100%; padding: 14px; margin-bottom: 16px; background: #111; border: 1px solid #333; color: #fff; border-radius: 8px; box-sizing: border-box; font-size: 16px; }
            button { width: 100%; padding: 14px; background: #fff; color: #000; border: none; border-radius: 8px; font-weight: 500; font-size: 16px; cursor: pointer; }
            .link { text-align: center; margin-top: 20px; color: #888; font-size: 14px; }
            a { color: #fff; }
        </style>
    </head>
    <body>
        <div class="box">
            <h1>KODE PULSE</h1>
            <form method="post" action="/auth/register">
                <input type="text" name="name" placeholder="Your Name" required>
                <input type="tel" name="phone" placeholder="Phone (+1...)" required>
                <input type="email" name="email" placeholder="Email" required>
                <input type="password" name="password" placeholder="Password" required>
                <button type="submit">Create Account</button>
            </form>
            <div class="link">Already have one? <a href="/auth/login">Log in</a></div>
        </div>
    </body>
    </html>
    """

@router.post("/register")
async def register(request: Request, db: Session = Depends(get_db)):
    form = await request.form()
    name = form.get("name")
    phone = form.get("phone")
    email = form.get("email")
    password = form.get("password")

    if db.query(Profile).filter(Profile.email == email).first():
        raise HTTPException(status_code=400, detail="Email already used")
    if db.query(Profile).filter(Profile.phone == phone).first():
        raise HTTPException(status_code=400, detail="Phone already used")

    profile = Profile(
        name=name,
        phone=phone,
        email=email,
        password_hash=hash_password(password)
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)

    response = RedirectResponse(url="/my-card", status_code=303)
    response.set_cookie(key="profile_id", value=str(profile.id), httponly=True)
    return response

@router.post("/login")
async def login(request: Request, db: Session = Depends(get_db)):
    form = await request.form()
    email = form.get("email")
    password = form.get("password")

    profile = db.query(Profile).filter(Profile.email == email).first()
    if not profile or not verify_password(password, profile.password_hash):
        raise HTTPException(status_code=400, detail="Invalid email or password")

    response = RedirectResponse(url="/my-card", status_code=303)
    response.set_cookie(key="profile_id", value=str(profile.id), httponly=True)
    return response