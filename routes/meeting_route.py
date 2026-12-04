from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.connection import get_db
from database.meeting_db import get_minutes_list, get_minutes_one
from schemas.meeting_schemas import (
    ChatRequest,
    ChatResponse,
    MinutesRead,
    ResumeRequest,
)
from services import meeting_service

meeting_router = APIRouter(tags=["Meeting"])

DbSession = Annotated[Session, Depends(get_db)]


# LLM, DB 호출이 동기라 def 로 작성 (스레드풀에서 실행됨)
@meeting_router.post("/chat")
def chat(req: ChatRequest) -> ChatResponse:
    return meeting_service.chat(req)


@meeting_router.post("/resume")
def resume(req: ResumeRequest) -> ChatResponse:
    return meeting_service.resume(req)


# 화면용 조회 API (LLM 거치지 않음)
@meeting_router.get("/minutes")
def minutes_list(db: DbSession) -> list[MinutesRead]:
    return get_minutes_list(db)


@meeting_router.get("/minutes/{minutes_id}")
def minutes_detail(minutes_id: int, db: DbSession) -> MinutesRead:
    result = get_minutes_one(minutes_id, db)
    if not result:
        raise HTTPException(404, f"{minutes_id}번 회의록은 없습니다")
    return result
