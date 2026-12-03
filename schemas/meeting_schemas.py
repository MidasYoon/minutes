from typing import Literal

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(description="예: 회의록 저장해줘 ...")


class ResumeRequest(BaseModel):
    thread_id: str
    decision: Literal["approve", "edit", "reject"]
    edited_args: dict | None = Field(
        None, description="edit 일 때 수정한 tool 인자 전체"
    )
    reason: str | None = Field(None, description="reject 일 때 거절 사유")


class ChatResponse(BaseModel):
    status: Literal["pending", "done"]
    thread_id: str
    answer: str | None = None
    actions: list[dict] = Field(
        default_factory=list, description="승인 대기 중인 tool 호출"
    )
