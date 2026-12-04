"""LangGraph 체크포인트 테이블 생성 (배포 전 한 번만 실행)

meeting-notes 폴더에서: python -m scripts.setup_checkpointer
서버 시작 시 자동 실행하지 않는 이유: 여러 대가 동시에 뜨면 마이그레이션 기록이 충돌할 수 있음
"""

from langgraph.checkpoint.mysql.pymysql import PyMySQLSaver

from database.connection import get_raw_connection

CHECKPOINT_TABLES = ["checkpoints", "checkpoint_blobs", "checkpoint_writes"]


def match_collation(conn):
    # 라이브러리 조회 SQL 의 json_table 컬럼은 utf8mb4 기본 콜레이션(MySQL 8: utf8mb4_0900_ai_ci)을 씀.
    # DB 기본 콜레이션이 다르면(예: utf8mb4_unicode_ci) 테이블도 그걸 따라가서
    # "Illegal mix of collations" 에러가 나므로, 체크포인트 테이블을 같은 콜레이션으로 맞춤.
    with conn.cursor() as cur:
        cur.execute("SELECT COLLATION(CONVERT('' USING utf8mb4))")
        (collation,) = cur.fetchone()
        for table in CHECKPOINT_TABLES:
            cur.execute(
                f"ALTER TABLE {table} CONVERT TO CHARACTER SET utf8mb4 COLLATE {collation}"
            )
    return collation


if __name__ == "__main__":
    with get_raw_connection() as conn:
        PyMySQLSaver(conn).setup()
        collation = match_collation(conn)
    print(f"checkpoint 테이블 준비 완료 (collation={collation})")
