from sqlalchemy.orm import Session
from sqlalchemy import desc
from api.database.models import ProductionForecastModel, RiskPredictionModel
from src.models import DataSource

class MLService:
    def __init__(self, db: Session = None):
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
        Retrieves MT4 DEMO prospectivity predictions for the spatial feature grid.
        Returns a list of ProspectivityResult records or None if artifact missing.
        """
        import sys
        from pathlib import Path

        repo_root = Path(__file__).resolve().parents[3]
        prospectivity_dir = repo_root / "gis" / "06_Prospectivity"
        if str(repo_root) not in sys.path:
            sys.path.insert(0, str(repo_root))
        if str(prospectivity_dir) not in sys.path:
            sys.path.insert(0, str(prospectivity_dir))

        model_path = repo_root / "models" / "prospectivity" / "mt4_rf_demo.joblib"
        if not model_path.exists():
            return None

        from data_loader import load_feature_grid, get_feature_matrix
        from model import load_model
        from predict import predict_prospectivity

        try:
            model = load_model(model_path)
            grid = load_feature_grid()
            features = get_feature_matrix(grid)
            return predict_prospectivity(
                model=model,
                features=features,
                grid_ids=grid["grid_id"],
                latitudes=grid["centroid_lat"],
                longitudes=grid["centroid_lon"],
            )
        except Exception:
            return None

