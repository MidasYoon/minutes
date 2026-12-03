from sqlalchemy.orm import Session

from models.meeting_model import MinutesTable
from schemas.meeting_schemas import Minutes, MinutesRead


def add_minutes(minutes: Minutes, db: Session):
    print("--- add minutes ---")
    data = minutes.model_dump(mode="json")
    print(data)
    minuteTable = MinutesTable(**data)
    db.add(minuteTable)
    db.commit()
    db.refresh(minuteTable)
    return MinutesRead.model_validate(minuteTable)


def get_minutes_one(minutes_id: int, db: Session):
    print("--- get_minutes_one ---")
    row = db.get(MinutesTable, minutes_id)
    if not row:
        return None
    return MinutesRead.model_validate(row)
