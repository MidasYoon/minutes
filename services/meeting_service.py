import uuid

from agents.meeting_agent import agent
from schemas.meeting_schemas import ChatRequest, ChatResponse, ResumeRequest


def chat(req: ChatRequest) -> ChatResponse:
    # 요청마다 새 thread_id 발급
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    result = agent.invoke(
        {"messages": [{"role": "user", "content": req.message}]}, config
    )

    return ChatResponse(
        status="done", thread_id=thread_id, answer=result["messages"][-1].text
    )


def resume(req: ResumeRequest) -> ChatResponse:
    # TODO: HITL 연동 전 임시 응답
    return ChatResponse(
        status="done", thread_id=req.thread_id, answer=f"받은 결정: {req.decision}"
    )
