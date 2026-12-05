"""Initialize and validate only an isolated, simulated MnSight database."""
from sqlalchemy import func, select, text

from api.database.config import SessionLocal, engine
from api.database.models import Mine, ProductionRecord
from api.database.seed import seed_database


def main():
    if engine is None or SessionLocal is None:
        raise SystemExit("Demo database connection is not configured.")
    with engine.begin() as connection:
        connection.execute(text("SELECT PostGIS_Version()"))
        if connection.scalar(text("SELECT to_regclass('public.mines')")):
            existing = set(connection.scalars(select(Mine.id)).all())
            if existing - {"SIM-MINE-A", "SIM-MINE-B"}:
                raise SystemExit("Refusing to initialize a non-demo database.")
    seed_database()
    with SessionLocal() as session:
        mines = set(session.scalars(select(Mine.id)).all())
        records = session.scalar(select(func.count()).select_from(ProductionRecord))
        if mines != {"SIM-MINE-A", "SIM-MINE-B"} or not records:
            raise SystemExit("Demo seed incomplete or database is not a fresh demo database.")
    print("PostGIS and the simulated database are ready.")


if __name__ == "__main__":
    main()
