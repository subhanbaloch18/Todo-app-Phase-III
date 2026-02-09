from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address
from .config import settings


def get_user_from_jwt(request: Request) -> str:
    """Extract user_id from JWT for per-user rate limiting. Falls back to IP."""
    try:
        auth_header = request.headers.get("authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header[7:]
            from jose import jwt
            payload = jwt.decode(
                token,
                settings.jwt_secret,
                algorithms=[settings.jwt_algorithm]
            )
            user_id = payload.get("sub")
            if user_id:
                return user_id
    except Exception:
        pass
    return get_remote_address(request)


limiter = Limiter(key_func=get_user_from_jwt)
