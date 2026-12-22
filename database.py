from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# sqlite3
# SQLALCHEMY_DATABASE_URL = "sqlite:///./todosapp.db"

# MySQL
# SQLALCHEMY_DATABASE_URL = (
#     "mysql+pymysql://root:password@localhost:3306/TodoApplicationDatabase"
# )

# postgres
SQLALCHEMY_DATABASE_URL = "postgresql+psycopg2://postgres.fcgzihultxxwowolwbik:hossain1997o@aws-1-ap-southeast-2.pooler.supabase.com:5432/postgres"
# sqlite3
# engine = create_engine(
#     SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
# )

# # postgres
engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(autoflush=False, autocommit=False, bind=engine)

Base = declarative_base()
