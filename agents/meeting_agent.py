from datetime import date

from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware
from langgraph.checkpoint.memory import InMemorySaver

from core.llm import get_llm

SYSTEM_PROMPT = """너는 회의록 정리 비서다. 오늘은 {today}이다.
날짜는 반드시 YYYY-MM-DD로 바꾼다. '금요일까지' 같은 표현도 오늘 기준으로 계산한다.
답변은 한국어로 짧게 한다."""


def make_prompt():
    return SYSTEM_PROMPT.format(today=date.today().isoformat())


agent = create_agent(
    model=get_llm(max_token=2048),
    tools=[],
    system_prompt=make_prompt(),
    middleware=[
        SummarizationMiddleware(
            model=get_llm(), trigger=("tokens", 4000), keep=("messages", 10)
        ),
    ],
    checkpointer=InMemorySaver(),
)
