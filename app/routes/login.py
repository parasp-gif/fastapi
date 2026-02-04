from fastapi import Depends, HTTPException, status
from fastapi.routing import APIRouter
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import Annotated

from app.constant.constant import BAD_LOIGIN_REQUEST, USER_ID, WRONG_CREDS
from app.database.db import get_db
from app.database.models import UserModel
from app.schemas.token import Token
from app.utils.login_util import create_access_token, verify_password


router = APIRouter(
    prefix='/login',
    tags=['Login']
)

@router.post('/')
def login(login_user: Annotated[OAuth2PasswordRequestForm, Depends()], db: Annotated[Session, Depends(get_db)]):
    user = db.query(UserModel).filter(UserModel.email == login_user.username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=BAD_LOIGIN_REQUEST)
    if not verify_password(login_user.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=WRONG_CREDS)
    user_dict = {USER_ID: user.id}
    return Token(**create_access_token(data=user_dict))
