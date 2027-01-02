
from datetime import datetime, timedelta,timezone
import jwt 
from config import settings 
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials


# creating the digital pass

def create_access_token(user_id: int , role:str) -> str: 
    payload = {
        "sub": str(user_id) ,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=30)
    }

    token = jwt.encode(payload, settings.secret_key, algorithm="HS256")
    return token


def decode_access_token(token: str) -> dict: 
        
    payload = jwt.decode(token, settings.secret_key, algorithms=["HS256"])
    return payload



bearer_scheme = HTTPBearer(auto_error=False)

def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)) -> dict:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Missing authorization header", headers={"WWW-Authenticate": "Bearer"})
    
    token = credentials.credentials
    try:
        payload = decode_access_token(token)
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired", headers={"WWW-Authenticate": "Bearer"})
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token", headers={"WWW-Authenticate": "Bearer"})

#check whether an authenticated user is an Admin.

def require_admin(current_user: dict =Depends(get_current_user)) -> dict:
    current_role =current_user.get("role")       
    if current_role != "admin":
        raise HTTPException(status_code= 403 , detail="Admin privileges required") 
    return current_user    

def require_student(current_user: dict =Depends(get_current_user)) -> dict:
    current_role =current_user.get("role")       
    if current_role != "student":
        raise HTTPException(status_code= 403 , detail="Student privileges required") 
    return current_user    