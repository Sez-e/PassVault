from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer
from models import User, UserCreate, Token, UserUpdate
from data import UserDatabase
from auth import AuthManager

router = APIRouter()
security = HTTPBearer()

db = UserDatabase()
auth_manager = AuthManager(db)


@router.post("/register", response_model=User)
async def register(user_data: UserCreate):
    return auth_manager.register_user(user_data)


@router.post("/login", response_model=Token)
async def login(username: str, password: str):
    user = auth_manager.authenticate_user(username, password)
    access_token = auth_manager.create_access_token(user.username)
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/users/me", response_model=User)
async def get_current_user(token: str = Depends(security)):
    return auth_manager.verify_token(token.credentials)


@router.get("/users/{user_id}", response_model=User)
async def get_user_by_id(user_id: int, token: str = Depends(security)):
    auth_manager.verify_token(token.credentials)
    user = db.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return User(**user.dict(exclude={'hashed_password'}))


@router.get("/users", response_model=list[User])
async def get_all_users(token: str = Depends(security)):
    auth_manager.verify_token(token.credentials)
    users = db.get_all_users()
    return [User(**{**user, "hashed_password": "hidden"}) for user in users]


@router.patch("/users/{user_id}", response_model=User)
async def update_user(user_id: int, user_update: UserUpdate, token: str = Depends(security)):
    current_user = auth_manager.verify_token(token.credentials)

    target_user = db.get_user_by_id(user_id)
    if not target_user or target_user.username != current_user.username:
        raise HTTPException(status_code=403, detail="Вы можете обновить только свой профиль")

    update_data = user_update.dict(exclude_unset=True)

    if 'password' in update_data:
        update_data['hashed_password'] = auth_manager.hash_password(update_data.pop('password'))

    updated_user = db.update_user(user_id, update_data)
    if not updated_user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    return User(**updated_user.dict(exclude={'hashed_password'}))


@router.delete("/users/{user_id}")
async def delete_user(user_id: int, token: str = Depends(security)):
    current_user = auth_manager.verify_token(token.credentials)

    target_user = db.get_user_by_id(user_id)
    if not target_user or target_user.username != current_user.username:
        raise HTTPException(status_code=403, detail="Вы можете удалить только свой профиль")

    success = db.delete_user(user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    return {"message": "Пользователь успешно удалён"}