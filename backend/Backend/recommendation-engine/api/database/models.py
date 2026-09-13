from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Integer, Date, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from geoalchemy2 import Geometry
from api.database.config import Base
import enum

class DataSourceEnum(str, enum.Enum):
    VERIFIED_INPUT = "VERIFIED_INPUT"
    MODEL_DERIVED = "MODEL_DERIVED"
    SIMULATED = "SIMULATED"

class Mine(Base):
    __tablename__ = "mines"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    state = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    
    # PostGIS geometry for spatial location (Point with SRID 4326 for WGS84)
    geometry = Column(Geometry('POINT', srid=4326))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    production_records = relationship("ProductionRecord", back_populates="mine")
    equipment = relationship("Equipment", back_populates="mine")
    schedules = relationship("MineSchedule", back_populates="mine")
    blasting_schedules = relationship("BlastingSchedule", back_populates="mine")


class ProductionRecord(Base):
    __tablename__ = "production_records"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    mine_id = Column(String, ForeignKey("mines.id"), nullable=False)
    record_date = Column(Date, nullable=False)
    actual_tonnage = Column(Float, nullable=True)
    target_tonnage = Column(Float, nullable=False)
    
    data_source = Column(SQLEnum(DataSourceEnum), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    mine = relationship("Mine", back_populates="production_records")


class Equipment(Base):
    __tablename__ = "equipment"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    equipment_id = Column(String, unique=True, index=True, nullable=False)
    mine_id = Column(String, ForeignKey("mines.id"), nullable=False)
    equipment_type = Column(String, nullable=False)
    status = Column(String, nullable=False)
    available_hours = Column(Float, nullable=False)
    
    data_source = Column(SQLEnum(DataSourceEnum), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    mine = relationship("Mine", back_populates="equipment")


class MineSchedule(Base):
    __tablename__ = "mine_schedules"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    mine_id = Column(String, ForeignKey("mines.id"), nullable=False)
    shift_id = Column(String, nullable=False)
    shift_date = Column(Date, nullable=False)
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=False)
    assigned_workers = Column(Integer, nullable=False)
    
    data_source = Column(SQLEnum(DataSourceEnum), nullable=False)

    mine = relationship("Mine", back_populates="schedules")


class BlastingSchedule(Base):
    __tablename__ = "blasting_schedules"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    mine_id = Column(String, ForeignKey("mines.id"), nullable=False)
    blast_id = Column(String, nullable=False)
    scheduled_time = Column(DateTime(timezone=True), nullable=False)
    location = Column(String, nullable=False)
    estimated_yield = Column(Float, nullable=True)
    
    data_source = Column(SQLEnum(DataSourceEnum), nullable=False)

    mine = relationship("Mine", back_populates="blasting_schedules")

class ProductionForecastModel(Base):
    __tablename__ = "production_forecasts"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    mine_id = Column(String, ForeignKey("mines.id"), nullable=False)
    forecast_date = Column(Date, nullable=False)
    predicted_tonnage = Column(Float, nullable=False)
    lower_bound_tonnage = Column(Float, nullable=True)
    upper_bound_tonnage = Column(Float, nullable=True)
    
    model_name = Column(String, nullable=True)
    model_version = Column(String, nullable=True)
    confidence = Column(Float, nullable=True)
    
    data_source = Column(SQLEnum(DataSourceEnum), nullable=False, default=DataSourceEnum.MODEL_DERIVED)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class RiskPredictionModel(Base):
    __tablename__ = "risk_predictions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    mine_id = Column(String, ForeignKey("mines.id"), nullable=False)
    risk_level = Column(String, nullable=False)
    expected_shortfall = Column(Float, nullable=False)
    probability = Column(Float, nullable=False)
    
    model_name = Column(String, nullable=True)
    model_version = Column(String, nullable=True)
    
    data_source = Column(SQLEnum(DataSourceEnum), nullable=False, default=DataSourceEnum.MODEL_DERIVED)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
