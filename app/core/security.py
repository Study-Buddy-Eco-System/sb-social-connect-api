from jose import JWTError, jwt

from app.core.config import settings


def decode_access_token(token: str) -> str:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        raise JWTError('Invalid or expired token')

    if payload.get('type') != 'access':
        raise JWTError('Token type mismatch')

    subject: str | None = payload.get('sub')
    if not subject:
        raise JWTError('Token missing subject')

    return subject
