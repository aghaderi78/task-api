import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.main import app
from app.database import Base, get_db

# یه دیتابیس SQLite جدا و in-memory فقط برای تست
# هیچ ربطی به دیتابیس واقعی پروژه نداره
TEST_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture()
def db_session():
    """
    این fixture برای هر تست یه دیتابیس تازه می‌سازه و بعدش پاکش می‌کنه.
    یعنی تست‌ها روی هم تاثیر نمی‌ذارن (test isolation).
    """
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_session):
    """
    این fixture یه TestClient میده که به‌جای دیتابیس واقعی،
    از db_session (دیتابیس تستی) استفاده می‌کنه.
    این تکنیک اسمش Dependency Override هست.
    """

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
