from sqlalchemy import create_engine, insert
from src.db.models import AuditLog
from datetime import datetime
from typing import Optional

engine = create_engine("sqlite:///poc.db")

def log_event(event_type: str, sku: Optional[str], payload: str):
    with engine.connect() as conn:
        stmt = insert(AuditLog).values(
            event_timestamp=datetime.now().isoformat(),
            event_type=event_type,
            sku=sku,
            payload=payload
        )
        conn.execute(stmt)
        conn.commit()
