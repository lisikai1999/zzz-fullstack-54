from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from datetime import datetime, timezone

from database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    sku = Column(String, unique=True, nullable=False)
    length = Column(Float, nullable=False)
    width = Column(Float, nullable=False)
    height = Column(Float, nullable=False)
    weight = Column(Float, nullable=False)
    max_load_capacity = Column(Float, default=0)
    is_fragile = Column(Boolean, default=False)
    orientation_constraint = Column(String, default="any")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class BoxType(Base):
    __tablename__ = "box_types"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    inner_length = Column(Float, nullable=False)
    inner_width = Column(Float, nullable=False)
    inner_height = Column(Float, nullable=False)
    max_weight = Column(Float, nullable=False)
    cost = Column(Float, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class PalletSpec(Base):
    __tablename__ = "pallet_specs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    length = Column(Float, nullable=False)
    width = Column(Float, nullable=False)
    max_stack_height = Column(Float, nullable=False)
    max_weight = Column(Float, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
