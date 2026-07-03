from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# در پروژه‌ی واقعی این از env variable میاد (DATABASE_URL)
SQLALCHEMY_DATABASE_URL = "sqlite:///./tasks.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    این تابع یه دیتابیس session میده و بعد از استفاده می‌بنده.
    نکته‌ی مهم: چون Dependency هست، تو تست می‌تونیم به‌راحتی
    override‌اش کنیم و یه دیتابیس تستی جایگزینش کنیم.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
