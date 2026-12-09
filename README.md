# Loan Eligibility Predictor

Predicts whether a loan application will be **Approved** or **Rejected** (Decision Tree, trained in `loan_eligibility_prediction.ipynb`).

The project has two parts, the same layout as the Titanic example:

| Folder | What it is |
|---|---|
| `backend/` | FastAPI service that loads the trained model and exposes `POST /predict` |
| `frontend/` | Streamlit app (the form) that sends the inputs to the API and shows the result |

## Run it on your computer
Use **Python 3.12**. You need two terminals.

**Terminal 1: backend**
```
cd backend
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```
Open http://127.0.0.1:8000/docs to test the API directly.

**Terminal 2: frontend**
```
cd frontend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
The frontend reads the API address from `frontend/.env` (`https://loan-eligibility-app265.streamlit.app/`).

## Put it online
1. **Push this folder to GitHub.** (`.env` is ignored on purpose.)
2. **Deploy the backend** on a host that runs Python web services, for example Render: New Web Service, pick the repo, set *Root Directory* = `backend`, *Build Command* = `pip install -r requirements.txt`, *Start Command* = `uvicorn main:app --host 0.0.0.0 --port $PORT`. Copy the public URL it gives you. (Free tiers sleep when idle, so the first request after a break can take up to a minute.)
3. **Deploy the frontend** on Streamlit Community Cloud: New app, pick the repo, *Main file path* = `frontend/app.py`. Under *Advanced settings, Secrets* add:
```
API_URL = "https://your-backend-url.onrender.com"
```

## Important
- The model file in `backend/models/` was saved with **scikit-learn 1.9.1**, which is pinned in `backend/requirements.txt`. If you retrain the model in your own environment, replace the model file and set the pin to the version you used. A mismatch can make the model fail to load.
- This is a learning project, not a tool for real decisions.
