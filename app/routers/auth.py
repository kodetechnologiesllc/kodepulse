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
<script>
document.querySelectorAll('input[type="password"]').forEach(input => {
    const wrapper = document.createElement('div');
    wrapper.style.position = 'relative';
    wrapper.style.width = '100%';

    input.parentNode.insertBefore(wrapper, input);
    wrapper.appendChild(input);

    input.style.paddingRight = '40px';

    const eye = document.createElement('span');
    eye.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#888" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>`;
    eye.style.position = 'absolute';
    eye.style.right = '12px';
    eye.style.top = '50%';
    eye.style.transform = 'translateY(-50%)';
    eye.style.cursor = 'pointer';
    eye.style.display = 'flex';
    eye.style.alignItems = 'center';
    eye.style.userSelect = 'none';

    eye.addEventListener('click', () => {
        if (input.type === 'password') {
            input.type = 'text';
            eye.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#888" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"></path><line x1="1" y1="1" x2="23" y2="23"></line></svg>`;
        } else {
            input.type = 'password';
            eye.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#888" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>`;
        }
    });

    wrapper.appendChild(eye);
});
</script>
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
        .password-wrapper { position: relative; }
        .password-wrapper input { padding-right: 44px; }
        .eye-toggle {
            position: absolute;
            right: 12px;
            top: 50%;
            transform: translateY(-50%);
            cursor: pointer;
            opacity: 0.6;
            transition: opacity 0.2s;
        }
        .eye-toggle:hover { opacity: 1; }
        .eye-toggle svg { width: 20px; height: 20px; stroke: #fff; fill: none; stroke-width: 2; }
    </style>
</head>
<body>
    <div class="box">
        <h1>KODE PULSE</h1>
        <form method="post" action="/auth/register">
            <input type="text" name="name" placeholder="Your Name" required>
            <input type="tel" name="phone" placeholder="Phone (+1...)" required>
            <input type="email" name="email" placeholder="Email" required>
            <div class="password-wrapper">
                <input type="password" name="password" placeholder="Password" required>
                <span class="eye-toggle" onclick="togglePassword(this)">
                    <svg viewBox="0 0 24 24">
                        <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                        <circle cx="12" cy="12" r="3"/>
                    </svg>
                </span>
            </div>
            <button type="submit">Create Account</button>
        </form>
        <div class="link">Already have one? <a href="/auth/login">Log in</a></div>
    </div>
    <script>
    function togglePassword(el) {
        const input = el.previousElementSibling;
        const svg = el.querySelector('svg');
        if (input.type === 'password') {
            input.type = 'text';
            svg.innerHTML = `
                <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"/>
                <line x1="1" y1="1" x2="23" y2="23"/>
            `;
        } else {
            input.type = 'password';
            svg.innerHTML = `
                <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                <circle cx="12" cy="12" r="3"/>
            `;
        }
    }
    </script>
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