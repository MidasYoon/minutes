from contextlib import asynccontextmanager

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import models.meeting_model  # noqa: F401  테이블 등록용
from database.connection import Base, engine
from routes.meeting_route import meeting_router

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("=== 서버 시작 시 설정 내용 추가 ===")
    print("Base.metadata : ", Base.metadata.tables)  # 등록된 테이블 목록
    Base.metadata.create_all(bind=engine)  # 없는 테이블 생성
    yield
    print("=== 서버 종료 시 설정 내용 추가 ===")


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(meeting_router, prefix="/meeting")

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
