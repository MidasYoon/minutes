from fastapi import APIRouter

from schemas.meeting_schemas import ChatRequest, ChatResponse, ResumeRequest
from services import meeting_service

meeting_router = APIRouter(tags=["Meeting"])


# LLM, DB 호출이 동기라 def 로 작성 (스레드풀에서 실행됨)
@meeting_router.post("/chat")
def chat(req: ChatRequest) -> ChatResponse:
    return meeting_service.chat(req)


@meeting_router.post("/resume")
def resume(req: ResumeRequest) -> ChatResponse:
    return meeting_service.resume(req)
