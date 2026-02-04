from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.schemas.response import ResponseUserSchema, UsersSchema
from app.utils.login_util import hash_password
from app.utils.otp import generate_otp
from app.database.models import UserModel, OTPModel
from app.schemas.request import (
    RegisterUserSchema,
    UpdatePasswordSchema,
    UserUpdateSchema,
    VerifyOTP,
    VerifyPasssword
)


class UserService:

    def create_user(self, user: RegisterUserSchema, db: Session):
        otp_check = db.query(OTPModel).filter(OTPModel.email == user.email).first()
        if otp_check is None:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Verify email")
        if not otp_check.is_email_verified:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Email not verified")
        db.delete(otp_check)
        hashed_password = hash_password(user.password)
        user_model = user.model_dump()
        user_model.pop('password')
        new_user = UserModel(**user_model, hashed_password=hashed_password)
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return ResponseUserSchema.model_validate(new_user)

    def get_all_user(self, db: Session):
        users = db.query(UserModel).all()
        return UsersSchema(users=[ResponseUserSchema.model_validate(u) for u in users])

    def get_user(self, id: int, db: Session):
        user = db.query(UserModel).filter(UserModel.id == id).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        return ResponseUserSchema.model_validate(user)

    def update_user(self, details: UserUpdateSchema, current_user: UserModel, db: Session):
        for key, value in details.model_dump(exclude_unset=True).items():
            setattr(current_user, key, value)
        db.commit()
        db.refresh(current_user)

    def delete_user(self, current_user: UserModel, db: Session):
        db.delete(current_user)
        current_user.token_version += 1
        db.commit()

    def update_password(self, password: UpdatePasswordSchema, db: Session, current_user: UserModel):
        current_user.hashed_password = hash_password(password.new_password)
        current_user.token_version += 1
        db.commit()
        db.refresh(current_user)

    def forget_password_request(self, email: str, db: Session):
        user = db.query(UserModel).filter(UserModel.email == email).first()
        if not user:
            return 
        otp = generate_otp()
        user.reset_otp = otp
        user.reset_otp_expiry = datetime.now(timezone.utc) + timedelta(minutes=5)
        db.commit()
        return otp

    def forget_password_verify(self, request_user: VerifyPasssword, db: Session):
        user = db.query(UserModel).filter(UserModel.email == request_user.email).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid request")
        if user.reset_otp != request_user.otp:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid OTP")
        if not user.reset_otp_expiry or user.reset_otp_expiry < datetime.now(timezone.utc):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="OTP expired")
        user.hashed_password = hash_password(request_user.new_password)
        user.reset_otp = None
        user.reset_otp_expiry = None
        db.commit()
        db.refresh(user)
        
    def send_otp(self, email: str, db: Session):
        user = db.query(OTPModel).filter(OTPModel.email == email).first()
        if not user:
            otp = generate_otp()
            user_otp = OTPModel(
                email=email,
                otp=otp,
                otp_expiry=datetime.now(timezone.utc) + timedelta(minutes=5)
            )
            db.add(user_otp)
            db.commit()
        else:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="OTP already sent.")
        return otp

    def verify_otp(self, request_user: VerifyOTP, db: Session):
        user = db.query(OTPModel).filter(OTPModel.email == request_user.email).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Can't verify user-email")
        if user.otp != request_user.otp:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid OTP")
        if not user.otp_expiry or user.otp_expiry < datetime.now(timezone.utc):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="OTP expired")
        user.is_email_verified = True
        db.add(user)
        db.commit()
        return "OTP verified Successfully"
