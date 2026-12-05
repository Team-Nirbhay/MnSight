FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY recommendation/requirements.txt /app/deploy/requirements-engine.txt
COPY deploy/requirements-gis.txt /app/deploy/requirements-gis.txt
RUN pip install --no-cache-dir -r /app/deploy/requirements-engine.txt -r /app/deploy/requirements-gis.txt \
    && useradd --create-home --uid 10001 appuser
COPY recommendation/api /app/recommendation/api
COPY recommendation/src /app/recommendation/src
COPY shared/mnsight_io /app/shared/mnsight_io
COPY gis/06_Prospectivity/*.py /app/gis/06_Prospectivity/
COPY gis/06_Labels/demo/balaghat_mt4_synthetic_demo_labels.csv /app/gis/06_Labels/demo/
COPY gis/07_Grid/balaghat_ml_feature_grid_100m.csv /app/gis/07_Grid/
COPY deploy/check_demo_db.py /app/deploy/check_demo_db.py
RUN python /app/gis/06_Prospectivity/run_pipeline.py --mode demo \
    && test -s /app/models/prospectivity/mt4_rf_demo.joblib
WORKDIR /app/recommendation
ENV PYTHONPATH=/app/recommendation:/app
USER appuser
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
