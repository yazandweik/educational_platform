
from datetime import datetime, timedelta,timezone
import jwt 
from config import settings 



def create_access_token(user_id: int , role:str) -> str: 
    payload = {
        "sub": user_id,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=30)
    }

    token = jwt.encode(payload, settings.secret_key, algorithm="HS256")
    return token


print(create_access_token(1, "student"))