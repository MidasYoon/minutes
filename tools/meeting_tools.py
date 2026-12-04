from langchain_core.tools import tool

from database.connection import SessionLocal
from database.meeting_db import (
    add_minutes,
    delete_minutes_one,
    get_minutes_one,
    update_minutes_one,
)
from schemas.meeting_schemas import Minutes, MinutesUpdate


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


@tool(args_schema=MinutesUpdate)
def update_minutes(**kwargs):
    """DB에 저장된 회의록 내용을 수정한다."""
    print("--- update tool ---")
    print(kwargs)
    with SessionLocal() as db:
        result = update_minutes_one(MinutesUpdate.model_validate(kwargs), db)
    if not result:
        return f"{kwargs['id']}번 회의록은 없습니다"
    return f"수정 완료 (id={result.id})"


@tool
def delete_minutes(minutes_id: int):
    """회의록 번호(minutes_id)에 해당하는 회의록을 삭제한다"""
    print("--- delete tool ---")
    print(minutes_id)
    with SessionLocal() as db:
        result = delete_minutes_one(minutes_id, db)
    if not result:
        return f"{minutes_id}번 회의록은 없습니다"
    return f"삭제 완료 (id={result})"


TOOLS = [save_minutes, get_minutes, update_minutes, delete_minutes]
