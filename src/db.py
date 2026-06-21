from collections.abc import AsyncGenerator
import uuid

from sqlalchemy import Column,Text,DateTime,ForeignKey
from sqlalchemy.ext.asyncio import  AsyncSession , create_async_engine,async_sessionmaker
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase,relationship
from datetime import datetime
DATABASE_URL = "sqlite+aiosqlite:///./test.db"

class Base(DeclarativeBase):
    pass


class Post(Base):
    __tablename__="post"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    caption = Column(Text, nullable=True)
    url = Column(Text, nullable=False)
    imagekit_file_id = Column(Text, nullable=False)
    file_type = Column(Text, nullable=False)
    file_name = Column(Text, nullable=False) 
    created_at = Column(DateTime, default=datetime.utcnow)


engine = create_async_engine(DATABASE_URL) # connection to the database
async_session_maker = async_sessionmaker(engine, expire_on_commit=False) # create a session maker for async sessions

async def create_db_tables():  # create the database tables 
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def get_async_session() -> AsyncGenerator[AsyncSession, None]: # FastAPI dependency that creates a database session, gives it to your route
    async with async_session_maker() as session:
        yield session




