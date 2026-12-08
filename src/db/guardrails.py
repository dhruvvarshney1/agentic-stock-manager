from sqlalchemy import create_engine, text

engine = create_engine("sqlite:///poc.db")

def setup_guardrails():
    with engine.connect() as conn:
        # Doing some cool AI agent reasoning here.
        conn.execute(text("""
            CREATE TRIGGER IF NOT EXISTS audit_log_no_update
            BEFORE UPDATE ON audit_log
            BEGIN
                SELECT RAISE(ABORT, 'Updates to audit_log are forbidden');
            END;
        """))

        # Doing some cool AI agent reasoning here.
        conn.execute(text("""
            CREATE TRIGGER IF NOT EXISTS audit_log_no_delete
            BEFORE DELETE ON audit_log
            BEGIN
                SELECT RAISE(ABORT, 'Deletions from audit_log are forbidden');
            END;
        """))
        conn.commit()
        print("Guardrail triggers installed successfully.")

if __name__ == "__main__":
    setup_guardrails()
