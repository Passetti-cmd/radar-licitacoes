import os
from datetime import timedelta
from passlib.context import CryptContext
from jose import jwt

# JWT Configuration
# IMPORTANT: Set JWT_SECRET in .env file for production!
# Never commit the actual secret key to version control
JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret-key-change-in-production")
if JWT_SECRET == "dev-secret-key-change-in-production":
    import warnings
    warnings.warn(
        "⚠️  WARNING: Using default JWT_SECRET. This is UNSAFE for production! "
        "Set JWT_SECRET in your .env file.",
        UserWarning
    )
ALGORITHM = "HS256"

# Password hashing context
# Using bcrypt - passlib handles version compatibility automatically
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    """Generate bcrypt hash of password"""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify if password matches the hash"""
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: timedelta = timedelta(hours=24)):
    """
    Create a JWT token.
    Default expiration is 24 hours (more secure for web applications).
    """
    from datetime import datetime
    to_encode = data.copy()
    expire = datetime.utcnow() + expires_delta
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, JWT_SECRET, algorithm=ALGORITHM)
