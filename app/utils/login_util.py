import jwt
from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from datetime import datetime, timedelta, timezone
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash

from app.constant.constant import AUTHENTICATE, BEARER, EXPIRY, INVALID_CREDS, TOKEN_URL, USER_ID
from app.database.db import get_db
from app.database.models import UserModel
from app.config.config import setting



password_hash = PasswordHash.recommended()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=TOKEN_URL)


def hash_password(plain_password: str) -> str:
    return password_hash.hash(plain_password)

def verify_password(plain_password: str, hashed_password: str) -> str:
    return password_hash.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({EXPIRY: expire})
    to_encode.update({"token_version": 0})
    encoded_jwt = jwt.encode(to_encode, setting.secret_key, algorithm=setting.algorithm)
    return {"access_token":encoded_jwt}

def verify_access_token(token: str, credentital_exception):
    try:
        decoded_token = jwt.decode(token, setting.secret_key, setting.algorithm)
        user_id = decoded_token.get(USER_ID)
        token_version = decoded_token.get("token_version")
        if not user_id or token_version is None:
            raise credentital_exception
    except jwt.InvalidTokenError as e:
        raise credentital_exception
    return user_id

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentital_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED, 
        detail=INVALID_CREDS,
        headers={AUTHENTICATE: BEARER}
    )
    user_id = verify_access_token(token, credentital_exception)
    current_user = db.query(UserModel).filter(UserModel.id == user_id).first()
    return current_user
