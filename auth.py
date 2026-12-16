
from datetime import datetime, timedelta,timezone
import jwt 
from config import settings 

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


print(decode_access_token(create_access_token(1, "admin")))