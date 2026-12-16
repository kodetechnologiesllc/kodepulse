import re
from urllib.parse import urlparse
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, hashed: str | None) -> bool:
    if not hashed:
        return False
    try:
        return pwd_context.verify(password, hashed)
    except Exception:
        return False


_HANDLE = re.compile(r"^[A-Za-z0-9_.\-]{1,64}$")
_HTTP_URL = re.compile(r"^https?://[^\s<>\"']+$", re.I)


_HOST = re.compile(r"^(?=.{1,253}$)([A-Za-z0-9](?:[A-Za-z0-9\-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,63}$")


def clean_web_url(value: str | None) -> str | None:
    """Only ever store real http(s) links with a proper domain (e.g. usekodepulse.com)."""
    v = (value or "").strip()
    if not v:
        return None
    if "://" not in v:
        v = "https://" + v
    if not _HTTP_URL.match(v):
        return None
    try:
        parsed = urlparse(v)
        host = parsed.hostname or ""
        parsed.port  # raises ValueError on junk like https://javascript:alert(1)
    except ValueError:
        return None
    return v[:300] if _HOST.match(host) else None


def clean_social(value: str | None, base_url: str) -> str | None:
    v = (value or "").strip()
    if not v:
        return None
    if "://" in v:
        return clean_web_url(v)
    v = v.lstrip("@").strip("/")
    return base_url + v if _HANDLE.match(v) else None


def safe_next(path: str | None, default: str = "/my-card") -> str:
    """Only allow redirects to paths on this site (blocks //evil.com style links)."""
    if path and path.startswith("/") and not path.startswith("//") and "\\" not in path:
        return path
    return default
