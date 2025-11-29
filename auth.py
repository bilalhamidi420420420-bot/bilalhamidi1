
import os, jwt, bcrypt
from datetime import datetime, timedelta
SECRET = os.environ.get('JWT_SECRET','change_me_replace')

def create_token(payload, minutes=1440):
    p = payload.copy()
    p['exp'] = datetime.utcnow() + timedelta(minutes=minutes)
    return jwt.encode(p, SECRET, algorithm='HS256')

def verify_token(token):
    try:
        jwt.decode(token, SECRET, algorithms=['HS256'])
        return True
    except Exception:
        return False

def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def verify_password(password, hashed):
    return bcrypt.checkpw(password.encode(), hashed.encode())
