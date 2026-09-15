from sqlalchemy.orm import Session
from sqlalchemy import desc
from api.database.models import ProductionForecastModel, RiskPredictionModel
from src.models import DataSource

class MLService:
    def __init__(self, db: Session):
        self.db = db
        
    def get_production_forecast(self, mine_id: str):
        """
        Retrieves the latest actual MODEL_DERIVED forecast from the ML table.
        Returns None if no prediction is available.
        """
        forecast = self.db.query(ProductionForecastModel)\
            .filter(ProductionForecastModel.mine_id == mine_id)\
            .order_by(desc(ProductionForecastModel.forecast_date))\
            .first()
            
        return forecast

    def get_risk_prediction(self, mine_id: str):
        """
        Retrieves the latest actual MODEL_DERIVED risk prediction from the ML table.
        Returns None if no prediction is available.
        """
        risk = self.db.query(RiskPredictionModel)\
            .filter(RiskPredictionModel.mine_id == mine_id)\
            .order_by(desc(RiskPredictionModel.created_at))\
            .first()
            
        return risk
        
    def get_prospectivity(self, mine_id: str = None):
        """
        Stub for future spatial prospectivity modeling.
        Always returns None because data/models are not yet available.
        """
        return None
