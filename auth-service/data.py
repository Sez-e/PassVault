from typing import List, Dict, Any
from models import UserInDB


class UserDatabase:
    def __init__(self):
        self.users: List[Dict[str, Any]] = []

    def get_all_users(self) -> List[Dict[str, Any]]:
        return self.users

    def save_users(self, users: List[Dict[str, Any]]):
        pass

    def get_user_by_username(self, username: str) -> UserInDB | None:
        for user_data in self.users:
            if user_data['username'] == username:
                return UserInDB(**user_data)
        return None

    def get_user_by_id(self, user_id: int) -> UserInDB | None:
        for user_data in self.users:
            if user_data['id'] == user_id:
                return UserInDB(**user_data)
        return None

    def create_user(self, user_data: Dict[str, Any]) -> UserInDB:
        user_id = len(self.users) + 1
        user_data['id'] = user_id
        user_data['is_active'] = True

        self.users.append(user_data)

        return UserInDB(**user_data)

    def update_user(self, user_id: int, update_data: Dict[str, Any]) -> UserInDB | None:
        for i, user_data in enumerate(self.users):
            if user_data['id'] == user_id:
                for key, value in update_data.items():
                    if value is not None:
                        user_data[key] = value
                self.users[i] = user_data
                return UserInDB(**user_data)
        return None

    def delete_user(self, user_id: int) -> bool:
        for i, user_data in enumerate(self.users):
            if user_data['id'] == user_id:
                self.users.pop(i)
                return True
        return False