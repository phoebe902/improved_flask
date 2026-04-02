import os
import jwt
from datetime import datetime

class Config:

    SECRET_KEY = "secret123"

    MYSQL_HOST = "localhost"
    MYSQL_USER = "root"
    MYSQL_PASSWORD =""
    MYSQL_DB = "improved_flask"

    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT =587
    MAIL_USE_TLS =True
    MAIL_USE_SSL = False 
    MAIL_USERNAME = 'febbedano0@gmail.com'
    MAIL_PASSWORD = 'jiwqawxlewqippey'

    UPLOAD_FOLDER = os.path.join(os.getcwd(), 'uploads')
def verify_token(token):
    try:
        decoded = jwt.decode(token, Config.SECRET_KEY, algorithms=["HS256"])

        # Optional: check expiration manually (jwt usually handles this)
        if 'exp' in decoded and datetime.utcnow().timestamp() > decoded['exp']:
            return None

        return decoded  # return user data

    except jwt.ExpiredSignatureError:
        print("Token expired")
        return None

    except jwt.InvalidTokenError:
        print("Invalid token")
        return None