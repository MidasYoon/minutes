from datetime import date, datetime

from sqlalchemy import JSON, Date, DateTime, Integer, String, Text
from sqlalchemy.orm import (
    Mapped,  # 타입 지정
    mapped_column,  # 컬럼 정의
)

from database.connection import Base  # 모델 Base


class Minutes(Base):
    __tablename__ = "minutes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(100))  # 회의 이름
    meeting_date: Mapped[date] = mapped_column(Date)  # 회의 날짜
    # 참석자 목록 예) ["김팀장", "이대리"]
    attendees: Mapped[list] = mapped_column(JSON)
    summary: Mapped[str] = mapped_column(Text)  # 한줄 요약
    decisions: Mapped[list] = mapped_column(JSON)  # 정해진 일 목록
    # 할일 목록 [{owner, task, due}, ...]
    action_items: Mapped[list] = mapped_column(JSON)
    # 생성 날짜
    create_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


MinutesTable = Minutes
