import uuid

from schemas.meeting_schemas import ChatRequest, ChatResponse, ResumeRequest


def chat(req: ChatRequest) -> ChatResponse:
    # TODO: LLM 연동 전 임시 응답
    thread_id = str(uuid.uuid4())
    return ChatResponse(
        status="done", thread_id=thread_id, answer=f"받은 메시지: {req.message}"
    )


def resume(req: ResumeRequest) -> ChatResponse:
    # TODO: HITL 연동 전 임시 응답
    return ChatResponse(
        status="done", thread_id=req.thread_id, answer=f"받은 결정: {req.decision}"
    )
