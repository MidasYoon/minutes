import re
import uuid

from fastapi import HTTPException
from langchain_core.messages import HumanMessage, ToolMessage
from langgraph.types import Command

from agents.meeting_agent import agent
from schemas.meeting_schemas import ChatRequest, ChatResponse, ResumeRequest


def _find_saved_id(messages: list) -> int | None:
    # save_minutes 결과 "저장 완료 (id=N)" 에서 id 추출
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage):
            break  # 이번 턴 이전 메시지는 보지 않음
        if isinstance(msg, ToolMessage) and msg.name in (
            "save_minutes",
            "update_minutes",
        ):
            match = re.search(r"id=(\d+)", msg.text)
            return int(match.group(1)) if match else None
    return None


def _to_response(result: dict, thread_id: str) -> ChatResponse:
    # 승인 대기면 pending, 끝났으면 done
    if "__interrupt__" in result:
        actions = result["__interrupt__"][0].value["action_requests"]
        return ChatResponse(status="pending", thread_id=thread_id, actions=actions)
    return ChatResponse(
        status="done",
        thread_id=thread_id,
        answer=result["messages"][-1].text,
        minutes_id=_find_saved_id(result["messages"]),
    )


def chat(req: ChatRequest) -> ChatResponse:
    # thread_id가 없을 때만 새로 발급
    thread_id = req.thread_id or str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    # 승인 대기 중인 thread 에 새 메시지를 넣으면 대화 상태가 깨짐
    if req.thread_id and agent.get_state(config).interrupts:
        raise HTTPException(409, "승인 대기 중인 요청을 먼저 처리해 주세요")

    result = agent.invoke(
        {"messages": [{"role": "user", "content": req.message}]}, config
    )

    return _to_response(result, thread_id)


def resume(req: ResumeRequest) -> ChatResponse:
    config = {"configurable": {"thread_id": req.thread_id}}

    # 승인 대기 중인 요청인지 확인
    state = agent.get_state(config)
    if not state.interrupts:
        raise HTTPException(404, "승인 대기 중인 요청이 없습니다")

    if req.decision == "approve":
        decision = {"type": "approve"}

    elif req.decision == "edit":
        if not req.edited_args:
            raise HTTPException(400, "edit 는 edited_args 가 필요합니다")
        # tool 이름은 대기 중인 요청에서 꺼냄
        name = state.interrupts[0].value["action_requests"][0]["name"]
        decision = {
            "type": "edit",
            "edited_action": {"name": name, "args": req.edited_args},
        }

    else:  # reject
        decision = {"type": "reject", "message": req.reason or "사용자가 거절했습니다"}

    result = agent.invoke(Command(resume={"decisions": [decision]}), config)

    return _to_response(result, req.thread_id)
