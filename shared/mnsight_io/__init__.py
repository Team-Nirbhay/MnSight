"""MnSight I/O contract layer."""

from .schemas.mine import Mine
from .schemas.production import ProductionRecord
from .schemas.exploration import ExplorationFeatureRecord
from .schemas.prospectivity import ProspectivityResult, ProspectivityClass
from .schemas.forecast import ProductionForecastResult, ForecastPoint
from .schemas.shortfall import ShortfallResult, ShortfallStatus, RiskLevel
from .schemas.recommendation import RecommendationResult, RecommendationScenario

SCHEMA_VERSION = "1.0"

__all__ = [
    "Mine", "ProductionRecord", "ExplorationFeatureRecord",
    "ProspectivityResult", "ProspectivityClass",
    "ProductionForecastResult", "ForecastPoint",
    "ShortfallResult", "ShortfallStatus", "RiskLevel",
    "RecommendationResult", "RecommendationScenario",
    "SCHEMA_VERSION",
]
