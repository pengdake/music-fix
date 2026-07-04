from fastapi_users import schemas
import uuid
import datetime

class UserRead(schemas.BaseUser[uuid.UUID]):
    created_at: datetime.date
    updated_at: datetime.date

class UserCreate(schemas.BaseUserCreate):
    created_at: datetime.date
    updated_at: datetime.date

class UserUpdate(schemas.BaseUserUpdate):
    created_at: datetime.date
    updated_at: datetime.date