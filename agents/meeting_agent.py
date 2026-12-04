from contextlib import contextmanager
from datetime import date

from langchain.agents import create_agent
from langchain.agents.middleware import (
    HumanInTheLoopMiddleware,
    SummarizationMiddleware,
)
from langgraph.checkpoint.mysql.pymysql import PyMySQLSaver

from core.llm import get_llm
from database.connection import get_raw_connection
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


class ReconnectingMySQLSaver(PyMySQLSaver):
    """끊긴 연결을 자동으로 다시 맺는 체크포인터"""

    # 연결 하나를 계속 쓰므로, RDS wait_timeout 등으로 끊기면 쓰기 직전에 재연결
    @contextmanager
    def _cursor(self, *, pipeline: bool = False):
        with self.lock:  # 다른 스레드의 쿼리와 겹치지 않게
            self.conn.ping(reconnect=True)
        with super()._cursor(pipeline=pipeline) as cur:
            yield cur


# 대화 상태를 MySQL 에 저장 → 서버 여러 대 / 재시작에도 승인 대기·대화 유지
# 테이블은 scripts/setup_checkpointer.py 로 한 번 만들어 둬야 함
checkpointer = ReconnectingMySQLSaver(get_raw_connection())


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
    checkpointer=checkpointer,
)
