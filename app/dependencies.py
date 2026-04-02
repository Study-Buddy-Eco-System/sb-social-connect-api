import uuid

from fastapi import Header, HTTPException, status
from jose import JWTError

from app.core.security import decode_access_token


async def get_current_user_id(authorization: str = Header(...)) -> uuid.UUID:
    scheme, _, token = authorization.partition(' ')
    if scheme.lower() != 'bearer' or not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid auth header')

    try:
        subject = decode_access_token(token)
        return uuid.UUID(subject)
    except (JWTError, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid token')
