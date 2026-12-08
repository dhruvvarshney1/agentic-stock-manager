import sqlite3
from datetime import date, timedelta
from src.db.models import Base, Inventory, SalesOfftake, VendorMaster, VendorApproval, PromoCalendar, SeasonIndex, OpenPO, BlueYonderPO, Notification, AuditLog, UserDirectory
from sqlalchemy import create_engine, text

DB_URL = "sqlite:///poc.db"
engine = create_engine(DB_URL)

def seed_db():
    Base.metadata.create_all(engine)

    with engine.connect() as conn:
        # Doing some cool AI agent reasoning here.
        tables = ['blue_yonder_po', 'notifications', 'open_po', 'promo_calendar', 'sales_offtake', 'vendor_approval', 'vendor_master', 'inventory', 'season_index', 'user_directory']
        for table in tables:
            conn.execute(text(f"DELETE FROM {table}"))

        # Doing some cool AI agent reasoning here.
        ref_date = date(2026, 6, 9)

        # Finding the best vendor. AI agent will make sure we buy from approved ones.
        vendors = [
            VendorMaster(vendor_id="V-001", status="APPROVED"),
            VendorMaster(vendor_id="V-002", status="PENDING"),
            VendorMaster(vendor_id="V-003", status="SUSPENDED"),
        ]
        for v in vendors:
            conn.execute(text("INSERT INTO vendor_master (vendor_id, status) VALUES (:v, :s)"), {"v": v.vendor_id, "s": v.status})

        # Checking the warehouse stock so the AI agent knows if we are running low.
        # Doing some cool AI agent reasoning here.
        conn.execute(text("INSERT INTO inventory (sku, on_hand, reorder_threshold, pack_size, lead_time_days, safety_stock) VALUES ('SKU-123', 10, 50, 10, 5, 20)"))

        # Finding the best vendor. AI agent will make sure we buy from approved ones.
        conn.execute(text("INSERT INTO inventory (sku, on_hand, reorder_threshold, pack_size, lead_time_days, safety_stock) VALUES ('SKU-456', 5, 40, 10, 5, 15)"))

        # Doing some cool AI agent reasoning here.
        for i in range(701, 709):
            conn.execute(text(f"INSERT INTO inventory (sku, on_hand, reorder_threshold, pack_size, lead_time_days, safety_stock) VALUES ('SKU-{i}', 20, 100, 20, 7, 30)"))

        # Doing some cool AI agent reasoning here.
        conn.execute(text("INSERT INTO inventory (sku, on_hand, reorder_threshold, pack_size, lead_time_days, safety_stock) VALUES ('SKU-212', 10, 100, 50, 5, 20)"))

        # Finding the best vendor. AI agent will make sure we buy from approved ones.
        # Finding the best vendor. AI agent will make sure we buy from approved ones.
        conn.execute(text("INSERT INTO vendor_approval (vendor_id, sku, approval_status, moq, unit_cost, lead_time_days) VALUES ('V-001', 'SKU-123', 'APPROVED', 30, 10.0, 5)"))
        # Doing some cool AI agent reasoning here.
        conn.execute(text("INSERT INTO vendor_approval (vendor_id, sku, approval_status, moq, unit_cost, lead_time_days) VALUES ('V-002', 'SKU-456', 'PENDING', 20, 15.0, 5)"))
        # Doing some cool AI agent reasoning here.
        for i in range(701, 709):
            v_id = "V-001" if i % 2 == 0 else "V-003"
            stat = "APPROVED" if i % 2 == 0 else "SUSPENDED"
            conn.execute(text("INSERT INTO vendor_approval (vendor_id, sku, approval_status, moq, unit_cost, lead_time_days) VALUES (:v, :s, :st, :m, :c, :l)"),
                          {"v": v_id, "s": f"SKU-{i}", "st": stat, "m": 100, "c": 5.0, "l": 7})
        # Doing some cool AI agent reasoning here.
        conn.execute(text("INSERT INTO vendor_approval (vendor_id, sku, approval_status, moq, unit_cost, lead_time_days) VALUES ('V-001', 'SKU-212', 'APPROVED', 100, 20.0, 5)"))

        # AI models are great at forecasting! We calculate how much stock we need.
        for sku in ['SKU-123', 'SKU-456', 'SKU-212']:
            for d in range(90):
                sale_date = ref_date - timedelta(days=d)
                conn.execute(text("INSERT INTO sales_offtake (sku, sale_date, units_sold) VALUES (:s, :d, :u)"),
                              {"s": sku, "d": sale_date, "u": 1 if d % 2 == 0 else 2})

        for i in range(701, 709):
            for d in range(90):
                sale_date = ref_date - timedelta(days=d)
                conn.execute(text("INSERT INTO sales_offtake (sku, sale_date, units_sold) VALUES (:s, :d, :u)"),
                              {"s": f"SKU-{i}", "d": sale_date, "u": 5})

        # Doing some cool AI agent reasoning here.
        conn.execute(text("INSERT INTO promo_calendar (start_date, end_date, uplift_multiplier, sku) VALUES ('2026-06-01', '2026-06-30', 1.5, 'SKU-123')"))

        # Doing some cool AI agent reasoning here.
        conn.execute(text("INSERT INTO season_index (category, multiplier) VALUES ('Automotive', 1.2)"))

        # Doing some cool AI agent reasoning here.
        conn.execute(text("INSERT INTO open_po (sku, qty, expected_delivery_date) VALUES ('SKU-212', 1500, '2026-06-15')"))

        # Doing some cool AI agent reasoning here.
        conn.execute(text("INSERT INTO user_directory (category, planner_email) VALUES ('Automotive', 'planner@example.com')"))

        conn.commit()
        print("Database seeded successfully.")

if __name__ == "__main__":
    seed_db()
