# Blood Bank Prediction Backend

FastAPI services for blood inventory, demand prediction, shortage risk, analytics, model evaluation, alerts, and CSV export.

## Setup

```powershell
cd Backend
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Start the API from the `Backend` directory:

```powershell
.\.venv\Scripts\python.exe -m uvicorn api.main:app --reload
```

Swagger documentation is available at `http://localhost:8000/docs`.

Runtime paths and CORS can be overridden with environment variables:

```text
BLOOD_BANK_DATA_PATH
INVENTORY_PATH
DEMAND_MODEL_PATH
SHORTAGE_MODEL_PATH
LABEL_ENCODER_PATH
CORS_ORIGINS        # comma-separated origins
```

## API

Prediction and health are available at both their legacy root paths and `/api` paths. Operations use the `/api` prefix:

```text
GET  /api/health
POST /api/predict
GET  /api/inventory
GET  /api/inventory/{blood_group}
POST /api/inventory
PUT  /api/inventory/{blood_group}
GET  /api/analytics
GET  /api/analytics/demand
GET  /api/analytics/shortage
GET  /api/models/comparison
GET  /api/models/performance
GET  /api/alerts
POST /api/alerts/generate
GET  /api/export/inventory
GET  /api/export/predictions
GET  /api/export/analytics
GET  /api/export/models
```

Inventory is persisted in `data/processed/inventory.json` and initialized from the actual raw dataset. Analytics and exports are derived from `data/raw/blood_bank_data.csv`. Model performance evaluates the chronological test split using the stored XGBoost artifacts plus newly evaluated comparison models.

Run backend tests with:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Streamlit companion

The optional Streamlit dashboard is a separate UI that calls this FastAPI service; it does not replace the Vercel frontend or host the API itself.

From the repository root, install its dependencies and start it with:

```powershell
python -m pip install -r requirements.txt
$env:BACKEND_API_URL = "http://localhost:8000/api"
python -m streamlit run Backend/streamlit_app.py
```

For Streamlit Community Cloud, deploy `Backend/streamlit_app.py` from this repository. Add a Streamlit secret named `BACKEND_API_URL` with the deployed API base, for example `https://blood-bank-demand-shortage-prediction-1.onrender.com/api`. Keep the FastAPI service deployed separately on Render. After the initial Streamlit deployment, pushing updates to the connected GitHub branch triggers Streamlit's redeploy; no Vercel change is needed for this companion app.
