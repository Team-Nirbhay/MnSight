import logging
from datetime import date, datetime, timezone, timedelta
from api.database.config import Base, engine, SessionLocal
from api.database.models import (
    Mine, ProductionRecord, Equipment, MineSchedule, BlastingSchedule, DataSourceEnum
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def seed_database():
    if engine is None or SessionLocal is None:
        logger.error("Database is not configured. Set DATABASE_URL and ensure the database is running.")
        return

    logger.info("Creating tables...")
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as e:
        logger.error(f"Failed to create tables. Ensure PostGIS is installed on the database. Error: {e}")
        return

    db = SessionLocal()
    try:
        # Check if already seeded
        if db.query(Mine).count() > 0:
            logger.info("Database already seeded. Skipping.")
            return

        logger.info("Seeding SIMULATED data...")

        # 1. Mines
        mine_a = Mine(
            id="SIM-MINE-A",
            name="Simulated Alpha Mine",
            state="Simulated State",
            latitude=21.1458,
            longitude=79.0882,
            geometry="SRID=4326;POINT(79.0882 21.1458)"
        )
        mine_b = Mine(
            id="SIM-MINE-B",
            name="Simulated Beta Mine",
            state="Simulated State",
            latitude=21.2000,
            longitude=79.1000,
            geometry="SRID=4326;POINT(79.1000 21.2000)"
        )
        db.add_all([mine_a, mine_b])
        db.commit()

        today = date.today()
        now = datetime.now(timezone.utc)

        # 2. Production Records
        prod_a = ProductionRecord(
            mine_id="SIM-MINE-A",
            record_date=today,
            actual_tonnage=None,
            target_tonnage=500.0,
            data_source=DataSourceEnum.SIMULATED
        )
        prod_b = ProductionRecord(
            mine_id="SIM-MINE-B",
            record_date=today,
            actual_tonnage=None,
            target_tonnage=300.0,
            data_source=DataSourceEnum.SIMULATED
        )
        db.add_all([prod_a, prod_b])

        # 3. Equipment
        eq1 = Equipment(
            equipment_id="EQ-SIM-1",
            mine_id="SIM-MINE-A",
            equipment_type="Excavator",
            status="OPERATIONAL",
            available_hours=12.0,
            data_source=DataSourceEnum.SIMULATED
        )
        eq2 = Equipment(
            equipment_id="EQ-SIM-2",
            mine_id="SIM-MINE-B",
            equipment_type="Dumper",
            status="IN_MAINTENANCE",
            available_hours=0.0,
            data_source=DataSourceEnum.SIMULATED
        )
        db.add_all([eq1, eq2])

        # 4. Schedules
        sch1 = MineSchedule(
            mine_id="SIM-MINE-A",
            shift_id="SHIFT-SIM-1",
            shift_date=today,
            start_time=now,
            end_time=now + timedelta(hours=8),
            assigned_workers=45,
            data_source=DataSourceEnum.SIMULATED
        )
        db.add(sch1)

        # 5. Blasting
        blast1 = BlastingSchedule(
            mine_id="SIM-MINE-A",
            blast_id="BLAST-SIM-1",
            scheduled_time=now + timedelta(hours=24),
            location="Sector 7G",
            estimated_yield=150.0,
            data_source=DataSourceEnum.SIMULATED
        )
        db.add(blast1)

        db.commit()
        logger.info("Database successfully seeded with purely SIMULATED data.")
    except Exception as e:
        db.rollback()
        logger.error(f"Error seeding database: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
