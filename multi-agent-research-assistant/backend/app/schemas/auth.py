"""
app/schemas/auth.py — Authentication Request and Response Schemas
================================================================
Pydantic models for auth endpoints.

Why separate Request and Response schemas?
    - Request schemas: what the client sends (includes passwords)
    - Response schemas: what the server returns (NEVER includes passwords)
    - This separation makes it impossible to accidentally leak password hashes

Pydantic validators enforce:
    - Email format validity
    - Password minimum strength requirements
    - No password returned in responses (field excluded)
"""

from pydantic import BaseModel, EmailStr, field_validator


class UserCreateRequest(BaseModel):
    """Request body for POST /auth/register."""
    email: EmailStr        # Pydantic validates email format automatically
    password: str
    full_name: str | None = None

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        """
        Enforce minimum password requirements.
        
        Production apps should require:
        - Minimum length
        - Mix of character types
        - Not in common password lists (pwned passwords API)
        
        For this project: minimum 8 characters.
        """
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")
        return v


class UserLoginRequest(BaseModel):
    """Request body for POST /auth/login (JSON alternative to form data)."""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """
    Response schema for user data.
    
    IMPORTANT: password, hashed_password are NEVER included here.
    FastAPI only serializes fields present in the response model.
    """
    id: str
    email: str
    full_name: str | None = None
    created_at: str
    message: str | None = None  # Informational message (Phase 1 placeholder)


class TokenResponse(BaseModel):
    """Response schema for POST /auth/login."""
    access_token: str          # The JWT token the client must store
    token_type: str            # Always "bearer"
    expires_in: int            # Seconds until expiration (for client-side countdown)
    message: str | None = None # Informational message
