from fastapi import HTTPException, status
from datetime import datetime, timedelta
import jwt
from bcrypt import hashpw, gensalt, checkpw
from models import User, UserCreate

# JWT настройки
SECRET_KEY = "auth-service-secret-key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


class AuthManager:
    def __init__(self, db):
        self.db = db

    def hash_password(self, password: str) -> str:
        hashed_bytes = hashpw(password.encode('utf-8'), gensalt())
        return hashed_bytes.decode('utf-8')

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

    def create_access_token(self, username: str) -> str:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode = {"sub": username, "exp": expire}
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt

    def register_user(self, user_data: UserCreate) -> User:
        if self.db.get_user_by_username(user_data.username):
            raise HTTPException(
                status_code=400,
                detail="Пользователь уже зарегистрирован"
            )

        hashed_password = self.hash_password(user_data.password)
        user_dict = {
            "username": user_data.username,
            "email": user_data.email,
            "hashed_password": hashed_password
        }

        user_in_db = self.db.create_user(user_dict)
        return User(**user_in_db.dict(exclude={'hashed_password'}))

    def authenticate_user(self, username: str, password: str) -> User:
        user = self.db.get_user_by_username(username)
        if not user or not self.verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Некорректное имя пользователя или пароль"
            )
        return User(**user.dict(exclude={'hashed_password'}))

    def verify_token(self, token: str) -> User:
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            username: str = payload.get("sub")
            if username is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Невалидный токен"
                )
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Срок действия токена истек"
            )
        except jwt.JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Невалидный токен"
            )

        user = self.db.get_user_by_username(username)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Пользователь не найден"
            )

        return User(**user.dict(exclude={'hashed_password'}))