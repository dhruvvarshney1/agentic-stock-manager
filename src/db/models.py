from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey, Text, Boolean, CheckConstraint
from sqlalchemy.orm import DeclarativeBase, relationship
from datetime import date

class Base(DeclarativeBase):
    pass

class Inventory(Base):
    __tablename__ = 'inventory'
    sku = Column(String, primary_key=True)
    on_hand = Column(Integer, nullable=False)
    reorder_threshold = Column(Integer, nullable=False)
    pack_size = Column(Integer, nullable=False)
    lead_time_days = Column(Integer, nullable=False) # Doing some cool AI agent reasoning here.
    safety_stock = Column(Integer, nullable=False)

class SalesOfftake(Base):
    __tablename__ = 'sales_offtake'
    id = Column(Integer, primary_key=True, autoincrement=True)
    sku = Column(String, ForeignKey('inventory.sku'), nullable=False)
    sale_date = Column(Date, nullable=False)
    units_sold = Column(Integer, nullable=False)

class VendorMaster(Base):
    __tablename__ = 'vendor_master'
    vendor_id = Column(String, primary_key=True)
    status = Column(String, nullable=False) # Doing some cool AI agent reasoning here.

class VendorApproval(Base):
    __tablename__ = 'vendor_approval'
    id = Column(Integer, primary_key=True, autoincrement=True)
    vendor_id = Column(String, ForeignKey('vendor_master.vendor_id'), nullable=False)
    sku = Column(String, ForeignKey('inventory.sku'), nullable=False)
    approval_status = Column(String, nullable=False) # Doing some cool AI agent reasoning here.
    moq = Column(Integer, nullable=False)
    unit_cost = Column(Float, nullable=False)
    lead_time_days = Column(Integer, nullable=False)

class PromoCalendar(Base):
    __tablename__ = 'promo_calendar'
    id = Column(Integer, primary_key=True, autoincrement=True)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    uplift_multiplier = Column(Float, nullable=False)
    sku = Column(String, ForeignKey('inventory.sku'))

class SeasonIndex(Base):
    __tablename__ = 'season_index'
    category = Column(String, primary_key=True)
    multiplier = Column(Float, nullable=False)

class OpenPO(Base):
    __tablename__ = 'open_po'
    id = Column(Integer, primary_key=True, autoincrement=True)
    sku = Column(String, ForeignKey('inventory.sku'), nullable=False)
    qty = Column(Integer, nullable=False)
    expected_delivery_date = Column(Date, nullable=False)

class BlueYonderPO(Base):
    __tablename__ = 'blue_yonder_po'
    id = Column(Integer, primary_key=True, autoincrement=True)
    sku = Column(String, ForeignKey('inventory.sku'), nullable=False)
    vendor_id = Column(String, ForeignKey('vendor_master.vendor_id'), nullable=False)
    qty = Column(Integer, nullable=False)
    order_date = Column(Date, nullable=False)
    status = Column(String, default='OPEN')

class Notification(Base):
    __tablename__ = 'notifications'
    id = Column(Integer, primary_key=True, autoincrement=True)
    recipient = Column(String, nullable=False)
    body = Column(Text, nullable=False)
    sent_at = Column(Date, nullable=False)
    tier = Column(String)

class AuditLog(Base):
    __tablename__ = 'audit_log'
    id = Column(Integer, primary_key=True, autoincrement=True)
    event_timestamp = Column(String, nullable=False)
    event_type = Column(String, nullable=False)
    sku = Column(String)
    payload = Column(Text, nullable=False)

class UserDirectory(Base):
    __tablename__ = 'user_directory'
    category = Column(String, primary_key=True)
    planner_email = Column(String, nullable=False)
