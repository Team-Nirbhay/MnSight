import pytest
import os
from sqlalchemy.orm import Session
from api.database.config import Base, engine, SessionLocal
from api.database.models import Mine, ProductionRecord, Equipment, MineSchedule, BlastingSchedule, DataSourceEnum
from api.database.repository import DatabaseRepository
from src.models import MineOperationalInput, DataSource
from datetime import date, datetime, timezone

def test_orm_models_can_be_imported():
    """Verify all ORM models import successfully"""
    assert Mine.__tablename__ == "mines"
    assert ProductionRecord.__tablename__ == "production_records"
    assert Equipment.__tablename__ == "equipment"
    assert MineSchedule.__tablename__ == "mine_schedules"
    assert BlastingSchedule.__tablename__ == "blasting_schedules"

def test_database_mapping_layer():
    """Verify that ORM objects correctly map into Pydantic models using a mock DB Session"""
    
    class MockQuery:
        def __init__(self, items):
            self.items = items
            
        def filter(self, *args, **kwargs):
            return self
            
        def order_by(self, *args, **kwargs):
            return self
            
        def first(self):
            return self.items[0] if self.items else None
            
        def all(self):
            return self.items

    class MockSession:
        def query(self, model):
            if model == Mine:
                mine = Mine(id="TEST-MINE", name="Test")
                return MockQuery([mine])
            elif model == ProductionRecord:
                prod = ProductionRecord(record_date=date.today(), target_tonnage=1000.0, data_source=DataSourceEnum.SIMULATED)
                return MockQuery([prod])
            elif model == Equipment:
                eq = Equipment(equipment_id="EQ-1", mine_id="TEST-MINE", equipment_type="Truck", status="OPERATIONAL", available_hours=10.0, data_source=DataSourceEnum.SIMULATED)
                return MockQuery([eq])
            elif model == MineSchedule:
                return MockQuery([])
            elif model == BlastingSchedule:
                return MockQuery([])
            return MockQuery([])

    mock_db = MockSession()
    repo = DatabaseRepository(mock_db)
    
    # Test Mapping
    op_input = repo.get_mine_operational_input("TEST-MINE")
    
    assert isinstance(op_input, MineOperationalInput)
    assert op_input.mine_id == "TEST-MINE"
    assert op_input.target.target_tonnage == 1000.0
    assert op_input.target.data_source == DataSource.SIMULATED
    
    # Verify equipment mapping
    assert len(op_input.equipment_fleet) == 1
    assert op_input.equipment_fleet[0].equipment_id == "EQ-1"
    assert op_input.equipment_fleet[0].status == "OPERATIONAL"
    assert op_input.equipment_fleet[0].data_source == DataSource.SIMULATED

@pytest.mark.skipif(engine is None, reason="Valid PostgreSQL DATABASE_URL is not available in environment.")
def test_real_database_connectivity_and_tables():
    """
    Actual database integration test.
    Only runs if a valid DATABASE_URL is provided in the environment.
    """
    # 1. Verify connection
    assert engine is not None
    try:
        # 2. Try creating tables (safe for MVP test, as long as it doesn't drop anything)
        Base.metadata.create_all(bind=engine)
        
        # 3. Test Session
        db: Session = SessionLocal()
        assert db is not None
        db.close()
    except Exception as e:
        pytest.fail(f"Real database connection or table creation failed: {e}")
