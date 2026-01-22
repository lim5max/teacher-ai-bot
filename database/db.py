from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy import select

import config
from .models import Base, User

# Создание асинхронного движка
engine = create_async_engine(config.DATABASE_URL, echo=False)

# Фабрика сессий
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def init_db():
    """Инициализация базы данных (создание таблиц)"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_user(telegram_id: int) -> User | None:
    """Получить пользователя по telegram_id"""
    async with async_session() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        return result.scalar_one_or_none()


async def create_user(
    telegram_id: int,
    username: str | None = None,
    first_name: str | None = None,
    referred_by: int | None = None
) -> User:
    """Создать нового пользователя"""
    async with async_session() as session:
        user = User(
            telegram_id=telegram_id,
            username=username,
            first_name=first_name,
            referred_by=referred_by
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return user


async def get_or_create_user(
    telegram_id: int,
    username: str | None = None,
    first_name: str | None = None,
    referred_by: int | None = None
) -> tuple[User, bool]:
    """Получить или создать пользователя. Возвращает (user, created)"""
    user = await get_user(telegram_id)
    if user:
        return user, False
    user = await create_user(telegram_id, username, first_name, referred_by)
    return user, True


async def update_user(telegram_id: int, **kwargs) -> User | None:
    """Обновить данные пользователя"""
    async with async_session() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        user = result.scalar_one_or_none()
        if user:
            for key, value in kwargs.items():
                if hasattr(user, key):
                    setattr(user, key, value)
            await session.commit()
            await session.refresh(user)
        return user


async def increment_referral_count(telegram_id: int) -> User | None:
    """Увеличить счётчик рефералов пользователя"""
    async with async_session() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        user = result.scalar_one_or_none()
        if user:
            user.referral_count += 1
            await session.commit()
            await session.refresh(user)
        return user


async def get_referral_count(telegram_id: int) -> int:
    """Получить количество рефералов пользователя"""
    user = await get_user(telegram_id)
    return user.referral_count if user else 0
