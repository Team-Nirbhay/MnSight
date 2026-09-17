import sys
from pathlib import Path
from sqlalchemy.orm import Session
from sqlalchemy import func
import sys
base_dir = Path(__file__).resolve().parent.parent.parent.parent.parent / "backend" / "recommendation-engine"
sys.path.append(str(base_dir))

from api.database.config import get_db, SessionLocal
from api.database.models import ProductionRecord, DataSourceEnum

def audit():
    if not SessionLocal:
        print("Database not configured.")
        return
        
    db = SessionLocal()
    try:
        # 1. How many production records exist?
        total_records = db.query(ProductionRecord).count()
        print(f"1. Total production records: {total_records}")
        
        # 2. What mine IDs have production records?
        mine_ids = db.query(ProductionRecord.mine_id).distinct().all()
        print(f"2. Mine IDs: {[m[0] for m in mine_ids]}")
        
        # 3. What date range do the records cover?
        date_range = db.query(func.min(ProductionRecord.record_date), func.max(ProductionRecord.record_date)).first()
        print(f"3. Date range: {date_range[0]} to {date_range[1]}")
        
        # 4 & 5. Actual and Target tonnage presence
        actual_present = db.query(ProductionRecord).filter(ProductionRecord.actual_tonnage.isnot(None)).count()
        target_present = db.query(ProductionRecord).filter(ProductionRecord.target_tonnage.isnot(None)).count()
        print(f"4. Records with actual_tonnage: {actual_present}/{total_records}")
        print(f"5. Records with target_tonnage: {target_present}/{total_records}")
        
        # 6 & 7. Data source counts
        data_sources = db.query(ProductionRecord.data_source, func.count(ProductionRecord.id)).group_by(ProductionRecord.data_source).all()
        print(f"6 & 7. Data source distribution:")
        for source, count in data_sources:
            print(f"   - {source.value}: {count}")
            
        # 9. Missing values
        missing_actual = db.query(ProductionRecord).filter(ProductionRecord.actual_tonnage.is_(None)).count()
        missing_target = db.query(ProductionRecord).filter(ProductionRecord.target_tonnage.is_(None)).count()
        print(f"9. Missing actual_tonnage: {missing_actual}, Missing target_tonnage: {missing_target}")
        
        # 10. Show 10 sample records
        print("\n10. Sample Records (limit 10):")
        samples = db.query(ProductionRecord).limit(10).all()
        for s in samples:
            print(f"   ID: {s.id}, Mine: {s.mine_id}, Date: {s.record_date}, Actual: {s.actual_tonnage}, Target: {s.target_tonnage}, Source: {s.data_source.value}")

    finally:
        db.close()

if __name__ == '__main__':
    audit()
