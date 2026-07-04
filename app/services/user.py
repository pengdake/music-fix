import uuid
from fastapi_users import BaseUserManager, UUIDIDMixin, InvalidPasswordException
from fastapi import Depends, Request
from app.models.user import User
from app.dependencies.services import get_user_write_db
from app.core.config import get_settings
from loguru import logger
from app.schemas.user import UserCreate

settings = get_settings()
SECRET = settings.auth_secret

class UserManager(UUIDIDMixin, BaseUserManager[User, get_user_write_db]):
    reset_password_token_secret = SECRET
    verification_token_secret = SECRET

    async def validate_password(self, password: str, user: UserCreate | User):
        if len(password) < 6:
            raise InvalidPasswordException(
                reason="Password should be at least 6 characters"
            )

    async def on_after_register(self, user: User, request: Request | None = None):
        logger.info(f"User {user.id} has registered.")

    async def on_after_forgot_password(
        self, user: User, token: str, request: Request | None = None
    ):
        logger.info(f"User {user.id} has forgot their password. Reset token: {token}")

    async def on_after_request_verify(
        self, user: User, token: str, request: Request | None = None
    ):
        logger.info(f"Verification requested for user {user.id}. Verification token: {token}")

    async def on_after_reset_password(self, user: User, request: Request | None = None):
        logger.info(f"User {user.id} has reset their password.")

async def get_user_manager(user_db=Depends(get_user_write_db)):
    yield UserManager(user_db)