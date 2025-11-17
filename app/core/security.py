from datetime import datetime, timedelta
import jwt
from passlib.context import CryptContext
from app.config import settings

# Use PBKDF2-SHA256 to avoid bcrypt backend issues and the 72-byte limitation.
# PBKDF2 is widely supported and doesn't rely on the native `bcrypt` package.
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

def get_password_hash(password: str) -> str:
    # bcrypt has a 72-byte maximum for passwords; truncate bytes to avoid runtime errors
    if isinstance(password, str):
        pw_bytes = password.encode("utf-8")
        if len(pw_bytes) > 72:
            # truncate to 72 bytes and decode back to str (ignore partial char if needed)
            password = pw_bytes[:72].decode("utf-8", errors="ignore")
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    # Mirror truncation behavior used when hashing so verification succeeds for long inputs
    if isinstance(plain, str):
        pw_bytes = plain.encode("utf-8")
        if len(pw_bytes) > 72:
            plain = pw_bytes[:72].decode("utf-8", errors="ignore")
    return pwd_context.verify(plain, hashed)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm="HS256")

def decode_access_token(token: str):
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
    except:
        return None
