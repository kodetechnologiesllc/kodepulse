from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from app.db import engine, Base, get_db
from app.routers import webhook, profiles, auth
import qrcode
import io
import base64

Base.metadata.create_all(bind=engine)

app = FastAPI(title="KODE Pulse")

app.include_router(webhook.router, prefix="/api")
app.include_router(profiles.router, prefix="/api/profiles")
app.include_router(auth.router, prefix="/auth")

templates = Jinja2Templates(directory="templates")

def get_current_profile(request: Request, db: Session = Depends(get_db)):
    profile_id = request.cookies.get("profile_id")
    if not profile_id:
        return None
    from app.models.profile import Profile
    return db.query(Profile).filter(Profile.id == int(profile_id)).first()

@app.get("/", response_class=HTMLResponse)
def landing(request: Request):
    return templates.TemplateResponse("landing.html", {"request": request})

@app.get("/p/{profile_id}", response_class=HTMLResponse)
def public_profile(request: Request, profile_id: int, db: Session = Depends(get_db)):
    from app.models.profile import Profile
    profile = db.query(Profile).filter(Profile.id == profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    # Use the live Render URL in production (change this later if needed)
    profile_url = str(request.base_url) + f"p/{profile_id}"
    qr = qrcode.QRCode(version=1, box_size=10, border=2)
    qr.add_data(profile_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    qr_b64 = base64.b64encode(buf.getvalue()).decode()

    return templates.TemplateResponse("profile.html", {
        "request": request,
        "profile": profile,
        "qr": qr_b64
    })

@app.get("/my-card", response_class=HTMLResponse)
def my_card(request: Request, profile = Depends(get_current_profile)):
    if not profile:
        return RedirectResponse(url="/auth/login", status_code=303)
    return templates.TemplateResponse("my_card.html", {
        "request": request,
        "profile": profile
    })

@app.post("/my-card")
async def update_my_card(request: Request, db: Session = Depends(get_db), profile = Depends(get_current_profile)):
    if not profile:
        return RedirectResponse(url="/auth/login", status_code=303)
    form = await request.form()
    profile.name = form.get("name")
    profile.title = form.get("title") or None
    profile.company = form.get("company") or None
    profile.email = form.get("email") or None
    profile.phone = form.get("phone") or None
    profile.website = form.get("website") or None
    profile.instagram = form.get("instagram") or None
    profile.facebook = form.get("facebook") or None
    profile.twitter = form.get("twitter") or None
    profile.linkedin = form.get("linkedin") or None
    profile.bio = form.get("bio") or None
    profile.show_email = form.get("show_email") == "on"
    profile.show_phone = form.get("show_phone") == "on"
    profile.show_website = form.get("show_website") == "on"
    profile.show_instagram = form.get("show_instagram") == "on"
    profile.show_facebook = form.get("show_facebook") == "on"
    profile.show_twitter = form.get("show_twitter") == "on"
    profile.show_linkedin = form.get("show_linkedin") == "on"
    profile.show_bio = form.get("show_bio") == "on"

    db.commit()
    return RedirectResponse(url="/my-card?saved=1", status_code=303)

@app.get("/logout")
def logout():
    response = RedirectResponse(url="/auth/login", status_code=303)
    response.delete_cookie("profile_id")
    return response