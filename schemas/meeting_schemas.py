from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):
    message: str = Field(description="예: 회의록 저장해줘 ...")
    thread_id: str | None = Field(
        None, description="이어서 대화할 thread. 없으면 새로 생성"
    )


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
    minutes_id: int | None = Field(
        None, description="이번 요청에서 저장/수정된 회의록 id"
    )
    actions: list[dict] = Field(
        default_factory=list, description="승인 대기 중인 tool 호출"
    )


class ActionItem(BaseModel):
    owner: str = Field(description="담당자 이름. 메모에 없으면 '미정'")
    task: str = Field(description="해야 할 일")
    due: date | None = Field(None, description="마감일 YYYY-MM-DD. 없으면 null")


class Minutes(BaseModel):
    title: str = Field(description="회의 종류. 예:주간회의, 고객사 미팅, 회고")
    meeting_date: date = Field(description="회의 날짜 YYYY-MM-DD. 연도가 없으면 올해")

    attendees: list[str] = Field(
        description="참석자 이름 목록. '전원'이면 ['팀원 전원']"
    )
    summary: str = Field(description="회의 내용 한 문장 요약")

    decisions: list[str] = Field(description="확정된 결정 사항 목록")
    action_items: list[ActionItem] = Field(description="담당자별 할 일 목록")


class MinutesUpdate(Minutes):
    id: int = Field(description="수정할 회의록 번호. get_minutes 로 확인한 id")
    model_config = ConfigDict()


class MinutesRead(Minutes):
    id: int
    create_at: datetime
    model_config = ConfigDict(from_attributes=True)


class ActionItemUpdate(BaseModel):
    id: int
    owner: str
    task: str
    due: date | None
