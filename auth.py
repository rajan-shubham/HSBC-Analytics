from datetime import datetime, timedelta
from typing import Optional
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from passlib.context import CryptContext
from jose import JWTError, jwt
from pydantic import BaseModel
from pymongo import MongoClient
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configuration
SECRET_KEY = "hsbcShubham"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# MongoDB Configuration
MONGODB_URI = os.getenv("MONGODB_URI")
DATABASE_NAME = os.getenv("DATABASE_NAME", "financial_aggregator")
USERS_COLLECTION = "users"

# Valid bank branch numbers
VALID_BRANCHES = [101, 102, 103, 104, 105]

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

# MongoDB connection
client = MongoClient(MONGODB_URI)
db = client[DATABASE_NAME]
users_collection = db[USERS_COLLECTION]

def init_db():
    """Initialize MongoDB collections and indexes"""
    try:
        users_collection.create_index("username", unique=True)
        print("MongoDB initialized successfully")
    except Exception as e:
        print(f"MongoDB initialization error: {e}")

class User(BaseModel):
    username: str
    bank_branch_number: int

class UserInDB(User):
    hashed_password: str
    created_at: datetime
    id: Optional[str] = None

class UserCreate(BaseModel):
    username: str
    password: str
    bank_branch_number: int

class UserLogin(BaseModel):
    username: str
    password: str
    bank_branch_number: int

class ForgotPasswordRequest(BaseModel):
    username: str
    bank_branch_number: int

class ResetPasswordRequest(BaseModel):
    username: str
    bank_branch_number: int
    new_password: str

class Token(BaseModel):
    access_token: str
    token_type: str

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def get_user(username: str) -> Optional[UserInDB]:
    try:
        user_data = users_collection.find_one({"username": username})
        if user_data:
            return UserInDB(
                id=str(user_data["_id"]),
                username=user_data["username"],
                hashed_password=user_data["hashed_password"],
                bank_branch_number=user_data["bank_branch_number"],
                created_at=user_data["created_at"]
            )
    except Exception as e:
        print(f"Error getting user: {e}")
    return None

def authenticate_user(username: str, password: str, bank_branch_number: int):
    user = get_user(username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    if user.bank_branch_number != bank_branch_number:
        return False
    return user

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(request: Request):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    # Only get token from cookies
    token = request.cookies.get("access_token")
    
    if not token:
        raise credentials_exception
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = get_user(username=username)
    if user is None:
        raise credentials_exception
    return user

def create_user(user_data: UserCreate) -> bool:
    if user_data.bank_branch_number not in VALID_BRANCHES:
        return False
    
    try:
        hashed_password = get_password_hash(user_data.password)
        user_doc = {
            "username": user_data.username,
            "hashed_password": hashed_password,
            "bank_branch_number": user_data.bank_branch_number,
            "created_at": datetime.utcnow()
        }
        users_collection.insert_one(user_doc)
        return True
    except Exception as e:
        print(f"Error creating user: {e}")
        return False

def reset_user_password(username: str, bank_branch_number: int, new_password: str) -> bool:
    """Reset user password after verification"""
    try:
        user = users_collection.find_one({
            "username": username,
            "bank_branch_number": bank_branch_number
        })
        
        if not user:
            return False
        
        hashed_password = get_password_hash(new_password)
        users_collection.update_one(
            {"username": username},
            {"$set": {"hashed_password": hashed_password}}
        )
        return True
    except Exception as e:
        print(f"Error resetting password: {e}")
        return False

def verify_user_exists(username: str, bank_branch_number: int) -> bool:
    """Verify if user exists with given username and branch number"""
    try:
        user = users_collection.find_one({
            "username": username,
            "bank_branch_number": bank_branch_number
        })
        return user is not None
    except Exception as e:
        print(f"Error verifying user: {e}")
        return False
