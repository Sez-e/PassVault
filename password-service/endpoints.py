from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer
from models import Password, PasswordCreate, PasswordUpdate
from data import PasswordDatabase
from encryption import EncryptionManager
import jwt

router = APIRouter()
security = HTTPBearer()

db = PasswordDatabase()
encryption = EncryptionManager()

# JWT настройки
SECRET_KEY = "auth-service-secret-key"
ALGORITHM = "HS256"


def verify_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=401,
            detail="Срок действия токена истек"
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=401,
            detail="Недействительный токен"
        )


def get_current_user_id(token: str = Depends(security)) -> int:
    payload = verify_token(token.credentials)
    username = payload.get("sub")
    return hash(username) % 1000


@router.get("/passwords", response_model=list[Password])
async def get_passwords(user_id: int = Depends(get_current_user_id)):
    return db.get_passwords_by_user(user_id)


@router.get("/passwords/{password_id}", response_model=Password)
async def get_password(password_id: int, user_id: int = Depends(get_current_user_id)):
    password = db.get_password_by_id(password_id)
    if not password or password.user_id != user_id:
        raise HTTPException(status_code=404, detail="Пароль не найден")
    return password


@router.post("/passwords", response_model=Password)
async def create_password(password_data: PasswordCreate, user_id: int = Depends(get_current_user_id)):
    encrypted_password = encryption.encrypt_password(password_data.password)

    password_dict = {
        "title": password_data.title,
        "website": password_data.website,
        "username": password_data.username,
        "user_id": user_id,
        "encrypted_password": encrypted_password
    }

    return db.create_password(password_dict)


@router.patch("/passwords/{password_id}", response_model=Password)
async def update_password(
        password_id: int,
        password_update: PasswordUpdate,
        user_id: int = Depends(get_current_user_id)
):
    existing_password = db.get_password_by_id(password_id)
    if not existing_password or existing_password.user_id != user_id:
        raise HTTPException(status_code=404, detail="Пароль не найден")

    update_data = password_update.dict(exclude_unset=True)

    if 'password' in update_data:
        update_data['encrypted_password'] = encryption.encrypt_password(update_data.pop('password'))

    updated_password = db.update_password(password_id, update_data)
    if not updated_password:
        raise HTTPException(status_code=404, detail="Пароль не найден")

    return updated_password


@router.delete("/passwords/{password_id}")
async def delete_password(password_id: int, user_id: int = Depends(get_current_user_id)):
    existing_password = db.get_password_by_id(password_id)
    if not existing_password or existing_password.user_id != user_id:
        raise HTTPException(status_code=404, detail="Пароль не найден")

    success = db.delete_password(password_id)
    if not success:
        raise HTTPException(status_code=404, detail="Пароль не найден")

    return {"message": "Пароль успешно удален"}


@router.get("/passwords/{password_id}/decrypt")
async def decrypt_password(password_id: int, user_id: int = Depends(get_current_user_id)):
    password = db.get_password_by_id(password_id)
    if not password or password.user_id != user_id:
        raise HTTPException(status_code=404, detail="Пароль не найден")

    try:
        decrypted_password = encryption.decrypt_password(password.encrypted_password)
        return {"decrypted_password": decrypted_password}
    except Exception as e:
        raise HTTPException(status_code=500, detail="Ошибка дешифрования")