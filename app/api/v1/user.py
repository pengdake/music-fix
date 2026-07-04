import uuid
from fastapi_users import FastAPIUsers
from fastapi import APIRouter
from app.models.user import User
from app.services.user import get_user_manager
from app.core.security import auth_backend

fastapi_users = FastAPIUsers[User, uuid.UUID](
    get_user_manager,
    [auth_backend],
)

current_active_user = fastapi_users.current_user(active=True)
