from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, field_validator


class SignupRequest(BaseModel):
    name: str = Field(max_length=100)
    email: EmailStr
    password: str = Field(min_length=8)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("name must not be empty or whitespace only")
        return value

    # mode="before" runs BEFORE EmailStr validation, so " Alice@IITR.ac.in "
    # becomes "alice@iitr.ac.in" instead of failing with 422
    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value):
        if isinstance(value, str):
            return value.strip().lower()
        return value

    @field_validator("password")
    @classmethod
    def reject_blank_password(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("password must not be blank or whitespace only")
        return value


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    created_at: datetime


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value):
        if isinstance(value, str):
            return value.strip().lower()
        return value


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class GroupCreateRequest(BaseModel):
    name: str = Field(max_length=100)

    # mode="before" strips first, so the 100-char limit applies to the trimmed name
    @field_validator("name", mode="before")
    @classmethod
    def strip_and_reject_blank(cls, v):
        if isinstance(v, str):
            v = v.strip()
            if not v:
                raise ValueError("name must not be blank")
        return v


class GroupResponse(BaseModel):
    id: int
    name: str
    created_by: int
    created_at: datetime


class GroupMemberAddRequest(BaseModel):
    email: EmailStr

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value):
        if isinstance(value, str):
            return value.strip().lower()
        return value


class GroupMemberResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    joined_at: datetime
