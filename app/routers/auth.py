from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.profile import Profile
from app.security import hash_password, safe_next, verify_password
from app.templating import templates

router = APIRouter()

ERRORS = {
    "invalid": "That email or password is incorrect.",
    "exists": "An account with that email or phone already exists.",
    "short": "Password must be at least 8 characters.",
    "missing": "Please fill in every field.",
}


def _page(request: Request, mode: str):
    code = request.query_params.get("error")
    return templates.TemplateResponse(request, "auth.html", {"mode": mode, "error": ERRORS.get(code)})


@router.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return _page(request, "register")


@router.post("/register")
def register(
    request: Request,
    name: str = Form(""),
    phone: str = Form(""),
    email: str = Form(""),
    password: str = Form(""),
    db: Session = Depends(get_db),
):
    name, phone, email = name.strip(), phone.strip(), email.strip().lower()
    if not (name and phone and email and password):
        return RedirectResponse("/auth/register?error=missing", status_code=303)
    if len(password) < 8:
        return RedirectResponse("/auth/register?error=short", status_code=303)

    if db.query(Profile).filter((Profile.email == email) | (Profile.phone == phone)).first():
        return RedirectResponse("/auth/register?error=exists", status_code=303)

    user = Profile(name=name, phone=phone, email=email, password_hash=hash_password(password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return RedirectResponse("/auth/register?error=exists", status_code=303)

    request.session["profile_id"] = user.id
    return RedirectResponse(safe_next(request.session.pop("next", None)), status_code=303)


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return _page(request, "login")


@router.post("/login")
def login(request: Request, email: str = Form(""), password: str = Form(""), db: Session = Depends(get_db)):
    user = db.query(Profile).filter(Profile.email == email.strip().lower()).first()
    if not user or not verify_password(password, user.password_hash):
        return RedirectResponse("/auth/login?error=invalid", status_code=303)
    request.session["profile_id"] = user.id
    return RedirectResponse(safe_next(request.session.pop("next", None)), status_code=303)
