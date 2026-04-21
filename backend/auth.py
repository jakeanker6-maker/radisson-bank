import bcrypt
from datetime import datetime, timedelta, timezone
import secrets


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))


def get_password_hash(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def generate_session_id() -> str:
    return secrets.token_urlsafe(32)


def create_expiry_time(hours: int = 24) -> datetime:
    return datetime.now(timezone.utc) + timedelta(hours=hours)