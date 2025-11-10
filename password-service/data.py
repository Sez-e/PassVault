from typing import List, Dict, Any
from models import Password


class PasswordDatabase:
    def __init__(self):
        self.passwords: List[Dict[str, Any]] = []

    def get_all_passwords(self) -> List[Dict[str, Any]]:
        return self.passwords

    def save_passwords(self, passwords: List[Dict[str, Any]]):
        pass

    def get_password_by_id(self, password_id: int) -> Password | None:
        for password_data in self.passwords:
            if password_data['id'] == password_id:
                return Password(**password_data)
        return None

    def get_passwords_by_user(self, user_id: int) -> List[Password]:
        return [Password(**p) for p in self.passwords if p['user_id'] == user_id]

    def create_password(self, password_data: Dict[str, Any]) -> Password:
        password_id = len(self.passwords) + 1
        password_data['id'] = password_id

        self.passwords.append(password_data)

        return Password(**password_data)

    def update_password(self, password_id: int, update_data: Dict[str, Any]) -> Password | None:
        for i, password_data in enumerate(self.passwords):
            if password_data['id'] == password_id:
                for key, value in update_data.items():
                    if value is not None:
                        password_data[key] = value
                self.passwords[i] = password_data
                return Password(**password_data)
        return None

    def delete_password(self, password_id: int) -> bool:
        """Удаляет пароль"""
        for i, password_data in enumerate(self.passwords):
            if password_data['id'] == password_id:
                self.passwords.pop(i)
                return True
        return False