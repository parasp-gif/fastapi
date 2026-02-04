from sqlalchemy import Column, String, DateTime, Integer, Boolean
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    pass

class UserModel(Base):
    __tablename__ = "users"
    
    id = Column(Integer, index=True, primary_key=True, nullable=False)  
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True)
    hashed_password = Column(String, nullable=False)
    is_email_verified = Column(Boolean, default=False)
    reset_otp = Column(String, nullable=True)
    reset_otp_expiry = Column(DateTime, nullable=True)
    token_version = Column(Integer, default=0, nullable=False)


class OTPModel(Base):
    __tablename__ = "otp"
    
    id = Column(Integer, index=True, primary_key=True, nullable=False)  
    email = Column(String, nullable=False, unique=True)
    otp = Column(String, nullable=True)
    otp_expiry = Column(DateTime(timezone=True), nullable=True)
    is_email_verified = Column(Boolean, default=False)
