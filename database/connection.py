import os

import pymysql
from dotenv import load_dotenv
from sqlalchemy import create_engine  # MySQL 연결
from sqlalchemy.engine import URL  # 접속 URL 생성
from sqlalchemy.orm import (
    DeclarativeBase,  # 테이블 모델 부모 클래스
    sessionmaker,  # 세션 생성
)

load_dotenv()  # .env 의 DB 설정 로드

# mysql+pymysql://아이디:비밀번호@주소:포트/DB이름
DATABASE_URL = URL.create(
    "mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "3306")),
    database=os.getenv("DB_NAME", "meeting"),
)

# echo=True : 실행 SQL 로그 출력
engine = create_engine(DATABASE_URL, echo=True)


# 테이블 모델은 Base 를 상속
class Base(DeclarativeBase):
    pass


# 세션 팩토리
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    print("데이터 베이스 연결 시작")
    db = SessionLocal()  # 세션 열기
    try:
        yield db  # 라우터에 전달
    finally:
        db.close()  # 세션 닫기
        print("데이터 베이스 연결 해제 - 종료")


def get_raw_connection():
    """SQLAlchemy 를 거치지 않는 pymysql 연결 (LangGraph 체크포인터용)"""
    return pymysql.connect(
        **DATABASE_URL.translate_connect_args(username="user"),
        autocommit=True,  # 체크포인터는 autocommit 연결 전제
    )
