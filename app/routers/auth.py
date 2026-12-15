from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from app.db import get_db
from app.models.profile import Profile

router = APIRouter()
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

# ------------------- TEMPORARY RESET (delete this later) -------------------
@router.get("/reset-password-temp")
def reset_password_temp(
    email: str,
    new_password: str,
    db: Session = Depends(get_db)
):
    user = db.query(Profile).filter(Profile.email == email).first()
    if not user:
        return {"error": "user not found"}
    user.hashed_password = get_password_hash(new_password)
    db.commit()
    return {"status": "password updated", "email": email}

# ------------------- REGISTER PAGE -------------------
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
            .eye-toggle { position: absolute; right: 12px; top: 50%; transform: translateY(-50%); cursor: pointer; opacity: 0.6; }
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
                svg.innerHTML = `<path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"/><line x1="1" y1="1" x2="23" y2="23"/>`;
            } else {
                input.type = 'password';
                svg.innerHTML = `<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/>`;
            }
        }
        </script>
    </body>
    </html>
    """

@router.post("/register")
def register(
    name: str = Form(...),
    phone: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    if db.query(Profile).filter(Profile.email == email).first():
        return RedirectResponse(url="/auth/register?error=email", status_code=303)
    if db.query(Profile).filter(Profile.phone == phone).first():
        return RedirectResponse(url="/auth/register?error=phone", status_code=303)

    hashed = get_password_hash(password)
    user = Profile(
        name=name,
        phone=phone,
        email=email,
        hashed_password=hashed
    )
    db.add(user)
    db.commit()
    return RedirectResponse(url="/auth/login?registered=1", status_code=303)

# ------------------- LOGIN PAGE -------------------
@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    error = request.query_params.get("error")
    msg = ""
    if error == "invalid":
        msg = "<p style='color:#ff5555; text-align:center; margin-bottom:16px;'>Invalid email or password</p>"
    elif error == "server":
        msg = "<p style='color:#ff5555; text-align:center; margin-bottom:16px;'>Something went wrong. Try again.</p>"

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Log In — KODE Pulse</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, sans-serif; background: #000; color: #fff; display: flex; justify-content: center; align-items: center; min-height: 100vh; margin: 0; }}
            .box {{ width: 100%; max-width: 360px; padding: 40px 24px; }}
            h1 {{ font-weight: 200; letter-spacing: 2px; text-align: center; margin-bottom: 32px; }}
            input {{ width: 100%; padding: 14px; margin-bottom: 16px; background: #111; border: 1px solid #333; color: #fff; border-radius: 8px; box-sizing: border-box; font-size: 16px; }}
            button {{ width: 100%; padding: 14px; background: #fff; color: #000; border: none; border-radius: 8px; font-weight: 500; font-size: 16px; cursor: pointer; }}
            .link {{ text-align: center; margin-top: 20px; color: #888; font-size: 14px; }}
            a {{ color: #fff; }}
            .password-wrapper {{ position: relative; }}
            .password-wrapper input {{ padding-right: 44px; }}
            .eye-toggle {{ position: absolute; right: 12px; top: 50%; transform: translateY(-50%); cursor: pointer; opacity: 0.6; }}
            .eye-toggle:hover {{ opacity: 1; }}
            .eye-toggle svg {{ width: 20px; height: 20px; stroke: #fff; fill: none; stroke-width: 2; }}
        </style>
    </head>
    <body>
        <div class="box">
            <h1>KODE PULSE</h1>
            {msg}
            <form method="post" action="/auth/login">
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
                <button type="submit">Log In</button>
            </form>
            <div class="link">Don't have an account? <a href="/auth/register">Create one</a></div>
        </div>
        <script>
        function togglePassword(el) {{
            const input = el.previousElementSibling;
            const svg = el.querySelector('svg');
            if (input.type === 'password') {{
                input.type = 'text';
                svg.innerHTML = `<path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"/><line x1="1" y1="1" x2="23" y2="23"/>`;
            }} else {{
                input.type = 'password';
                svg.innerHTML = `<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/>`;
            }}
        }}
        </script>
    </body>
    </html>
    """

@router.post("/login")
def login(
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    try:
        user = db.query(Profile).filter(Profile.email == email).first()
        if not user or not getattr(user, "hashed_password", None):
            return RedirectResponse(url="/auth/login?error=invalid", status_code=303)

        if not verify_password(password, user.hashed_password):
            return RedirectResponse(url="/auth/login?error=invalid", status_code=303)

        # Success
        response = RedirectResponse(url="/my-card", status_code=303)
        return response

    except Exception as e:
        print(f"LOGIN ERROR: {str(e)}")
        return RedirectResponse(url="/auth/login?error=server", status_code=303)