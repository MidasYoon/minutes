from sqlalchemy import select
from sqlalchemy.orm import Session

from models.meeting_model import MinutesTable
from schemas.meeting_schemas import Minutes, MinutesRead, MinutesUpdate


def add_minutes(minutes: Minutes, db: Session):
    print("--- add minutes ---")
    data = minutes.model_dump(mode="json")
    print(data)
    minuteTable = MinutesTable(**data)
    db.add(minuteTable)
    db.commit()
    db.refresh(minuteTable)
    return MinutesRead.model_validate(minuteTable)


def update_minutes_one(minutes: MinutesUpdate, db: Session):
    print("--- update minutes ---")
    row = db.get(MinutesTable, minutes.id)
    if not row:
        return None
    print("수정 전 확인", MinutesRead.model_validate(row))
    data = minutes.model_dump(mode="json", exclude={"id"})
    for key, value in data.items():
        setattr(row, key, value)
    db.commit()
    db.refresh(row)
    print("수정 후 확인", MinutesRead.model_validate(row))
    return MinutesRead.model_validate(row)


def delete_minutes_one(minutes_id: int, db: Session):
    print("--- delete minutes one ---")
    row = db.get(MinutesTable, minutes_id)
    if not row:
        return None
    db.delete(row)
    db.commit()
    print("삭제 개수 : ", minutes_id)
    return minutes_id


def get_minutes_one(minutes_id: int, db: Session):
    print("--- get_minutes_one ---")
    row = db.get(MinutesTable, minutes_id)
    if not row:
        return None
    return MinutesRead.model_validate(row)


def get_minutes_list(db: Session):
    print("--- get_minutes_list ---")
    rows = db.scalars(select(MinutesTable).order_by(MinutesTable.id.desc())).all()
    return [MinutesRead.model_validate(row) for row in rows]
