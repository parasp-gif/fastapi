
from pydantic import BaseModel, EmailStr


class RegisterUserSchema(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    password: str 


class UserUpdateSchema(BaseModel):
    first_name: str
    last_name: str


class ForgetPasswordSchema(BaseModel):
    old_password: str
    new_password: str


class UpdatePasswordSchema(BaseModel):
    new_password: str


class ForgetPasswordRequest(BaseModel):
    email: EmailStr


class VerifyPasssword(BaseModel):
    email: EmailStr
    otp: int
    new_password: str


class VerifyOTP(BaseModel):
    email: EmailStr
    otp: str
    