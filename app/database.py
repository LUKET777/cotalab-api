from sqlalchemy import URL, create_engine
from sqlalchemy.orm import Session

from app.config import settings

url = URL.create(
    "postgresql+psycopg",
    username=settings.postgres_user,
    password=settings.postgres_password,
    host=settings.postgres_host,
    port=settings.postgres_port,
    database=settings.postgres_db,
)

engine = create_engine(url, connect_args={"connect_timeout": 3})


def get_db():
    with Session(engine) as session:
        yield session
