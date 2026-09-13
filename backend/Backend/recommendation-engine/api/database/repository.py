from sqlalchemy.orm import Session
from sqlalchemy import desc
from api.database.models import Mine, ProductionRecord, Equipment, MineSchedule, BlastingSchedule
from src.models import (
    MineOperationalInput, 
    ProductionForecast, 
    ProductionTarget, 
    ShortfallRisk,
    EquipmentAvailability,
    MineScheduleInformation,
    BlastingScheduleInformation,
    DataSource
)
from datetime import date, datetime, timezone

class DatabaseRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_mines(self) -> list[Mine]:
        """Returns all available mines."""
        return self.db.query(Mine).all()

    def get_mine(self, mine_id: str) -> Mine:
        """Returns a specific mine or raises ValueError."""
        mine = self.db.query(Mine).filter(Mine.id == mine_id).first()
        if not mine:
            raise ValueError(f"Mine with id {mine_id} not found in database.")
        return mine
        
    def get_forecast(self, mine_id: str) -> ProductionForecast:
        """Retrieves or simulates a forecast for the given mine."""
        # Ensure mine exists first
        self.get_mine(mine_id)
        
        # Check if actual ML prediction exists
        from api.services.ml_service import MLService
        ml_service = MLService(self.db)
        model_forecast = ml_service.get_production_forecast(mine_id)
        
        if model_forecast:
            return ProductionForecast(
                forecast_date=model_forecast.forecast_date,
                predicted_tonnage=model_forecast.predicted_tonnage,
                lower_bound_tonnage=model_forecast.lower_bound_tonnage,
                upper_bound_tonnage=model_forecast.upper_bound_tonnage,
                data_source=DataSource(model_forecast.data_source.value)
            )
        
        # Fallback to simulated logic
        target_record = self.db.query(ProductionRecord)\
            .filter(ProductionRecord.mine_id == mine_id)\
            .order_by(desc(ProductionRecord.record_date))\
            .first()
            
        target_date = target_record.record_date if target_record else date.today()
        target_tonnage = target_record.target_tonnage if target_record else 0.0
        
        # Inject basic stubs or mock them as SIMULATED
        return ProductionForecast(
            forecast_date=target_date,
            predicted_tonnage=target_tonnage * 0.9 if target_tonnage > 0 else 0.0,
            lower_bound_tonnage=target_tonnage * 0.8,
            upper_bound_tonnage=target_tonnage * 0.95,
            data_source=DataSource.SIMULATED
        )
        
    def get_risk(self, mine_id: str) -> ShortfallRisk:
        """Retrieves or simulates shortfall risk for the given mine."""
        self.get_mine(mine_id)
        
        from api.services.ml_service import MLService
        ml_service = MLService(self.db)
        model_risk = ml_service.get_risk_prediction(mine_id)
        
        if model_risk:
            return ShortfallRisk(
                risk_level=model_risk.risk_level,
                probability=model_risk.probability,
                expected_shortfall=model_risk.expected_shortfall,
                data_source=DataSource(model_risk.data_source.value)
            )
        
        target_record = self.db.query(ProductionRecord)\
            .filter(ProductionRecord.mine_id == mine_id)\
            .order_by(desc(ProductionRecord.record_date))\
            .first()
            
        target_tonnage = target_record.target_tonnage if target_record else 0.0
        forecast_tonnage = target_tonnage * 0.9 if target_tonnage > 0 else 0.0
        
        return ShortfallRisk(
            risk_level="medium",
            probability=0.7,
            expected_shortfall=target_tonnage - forecast_tonnage,
            data_source=DataSource.SIMULATED
        )

    def get_mine_operational_input(self, mine_id: str) -> MineOperationalInput:
        """
        Retrieves operational data from PostgreSQL and maps it to the strictly validated
        Pydantic models expected by the Recommendation Engine.
        """
        mine = self.get_mine(mine_id)

        # Get latest production target
        target_record = self.db.query(ProductionRecord)\
            .filter(ProductionRecord.mine_id == mine_id)\
            .order_by(desc(ProductionRecord.record_date))\
            .first()
            
        if target_record:
            target = ProductionTarget(
                target_date=target_record.record_date,
                target_tonnage=target_record.target_tonnage,
                data_source=DataSource(target_record.data_source.value)
            )
        else:
            target = ProductionTarget(
                target_date=date.today(),
                target_tonnage=0.0,
                data_source=DataSource.SIMULATED
            )

        forecast = self.get_forecast(mine_id)
        risk = self.get_risk(mine_id)

        # Map Equipment
        equipments = self.db.query(Equipment).filter(Equipment.mine_id == mine_id).all()
        equipment_list = [
            EquipmentAvailability(
                equipment_id=e.equipment_id,
                equipment_type=e.equipment_type,
                status=e.status,
                available_hours=e.available_hours,
                current_location=e.mine_id,
                data_source=DataSource(e.data_source.value)
            ) for e in equipments
        ]

        # Map Mine Schedules
        schedules = self.db.query(MineSchedule).filter(MineSchedule.mine_id == mine_id).all()
        schedule_list = [
            MineScheduleInformation(
                shift_id=s.shift_id,
                shift_date=s.shift_date,
                start_time=s.start_time,
                end_time=s.end_time,
                assigned_workers=s.assigned_workers,
                data_source=DataSource(s.data_source.value)
            ) for s in schedules
        ]

        # Map Blasting Schedules
        blasting = self.db.query(BlastingSchedule).filter(BlastingSchedule.mine_id == mine_id).all()
        blasting_list = [
            BlastingScheduleInformation(
                blast_id=b.blast_id,
                scheduled_time=b.scheduled_time,
                location=b.location,
                estimated_yield=b.estimated_yield,
                data_source=DataSource(b.data_source.value)
            ) for b in blasting
        ]

        # Return the strictly validated Pydantic model
        return MineOperationalInput(
            mine_id=mine_id,
            current_forecast=forecast,
            target=target,
            shortfall_risk=risk,
            equipment_fleet=equipment_list,
            schedules=schedule_list,
            blasting_schedules=blasting_list,
            constraints=[] # To be populated by engine or separate DB tables later
        )
