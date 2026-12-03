from langchain_core.tools import tool

from database.connection import SessionLocal
from database.meeting_db import add_minutes, get_minutes_one
from schemas.meeting_schemas import Minutes


@tool(args_schema=Minutes)
def save_minutes(**kwargs):
    """회의 메모를 정리한 내용을 회의록 DB에 새로 저장한다"""
    print("--- save tool ---")
    print(kwargs)
    with SessionLocal() as db:
        result = add_minutes(Minutes.model_validate(kwargs), db)
    return f"저장 완료 (id={result.id})"


@tool
def get_minutes(minutes_id: int):
    """회의록 번호(minutes_id)로 회의록 하나의 전체 내용을 조회한다"""
    print("--- get tool ---")
    with SessionLocal() as db:
        result = get_minutes_one(minutes_id, db)
    if not result:
        return f"{minutes_id}번 회의록은 없습니다"
    return result.model_dump_json()


TOOLS = [save_minutes, get_minutes]
