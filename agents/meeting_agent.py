from datetime import date

from langchain.agents import create_agent
from langchain.agents.middleware import (
    HumanInTheLoopMiddleware,
    SummarizationMiddleware,
)
from langgraph.checkpoint.memory import InMemorySaver

from core.llm import get_llm
from tools.meeting_tools import TOOLS

SYSTEM_PROMPT = """너는 회의록 정리 비서다. 오늘은 {today}이다.
사용자가 회의 메모를 주면 내용을 정리해 save_minutes로 저장한다.
날짜는 반드시 YYYY-MM-DD로 바꾼다. '금요일까지' 같은 표현도 오늘 기준으로 계산한다.
기존 회의록 수정 요청은 수정 전에 get_minutes로 전체 내용을 조회한 뒤, 바꿀 부분만 고친 전체 내용을 update_minutes에 넘긴다.
삭제 요청은 get_minutes로 대상 회의록을 확인한 뒤 delete_minutes를 호출한다
단, 이 대화에서 이미 저장/조회한 회의록이면 그 id를 그대로 사용한다.
저장이 거절되면 거절 사유를 반영해 사용자에게 필요한 정보를 질문한다.
답변은 한국어로 짧게 한다."""


def make_prompt():
    return SYSTEM_PROMPT.format(today=date.today().isoformat())


agent = create_agent(
    model=get_llm(max_token=2048),
    tools=TOOLS,
    system_prompt=make_prompt(),
    middleware=[
        HumanInTheLoopMiddleware(
            interrupt_on={
                "save_minutes": {"allowed_decisions": ["approve", "edit", "reject"]},
                "update_minutes": {"allowed_decisions": ["approve", "edit", "reject"]},
                "delete_minutes": {"allowed_decisions": ["approve", "reject"]},
            },
            description_prefix="DB 변경 작업 승인 필요",
        ),
        SummarizationMiddleware(
            model=get_llm(), trigger=("tokens", 4000), keep=("messages", 10)
        ),
    ],
    checkpointer=InMemorySaver(),
)
