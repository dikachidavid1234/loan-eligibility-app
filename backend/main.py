from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field


# locate and load our model
MODEL_PATH = Path(__file__).parent / "models" / "loan_model.joblib"
bundle = joblib.load(MODEL_PATH)
model = bundle["model"]
features = bundle["features"]

# create the fast api
app = FastAPI(
    title="Loan Eligibility Prediction API",
    description="An API that predicts whether a loan application will be approved",
    version="1.0"
)


# define the expected applicant information
class Applicant(BaseModel):
    no_of_dependents: int = Field(ge=0, le=5)
    education: Literal["Graduate", "Not Graduate"]
    self_employed: Literal["No", "Yes"]
    income_annum: float = Field(gt=0)
    loan_amount: float = Field(gt=0)
    loan_term: int = Field(ge=2, le=20)
    cibil_score: int = Field(ge=300, le=900)
    residential_assets_value: float = Field(ge=0)
    commercial_assets_value: float = Field(ge=0)
    luxury_assets_value: float = Field(ge=0)
    bank_asset_value: float = Field(ge=0)


# Api for home page / Health check
@app.get("/")
def home():
    return {
        "message": "Loan eligibility prediction API is running."
    }


# prediction endpoint
@app.post("/predict")
def predict_loan(applicant: Applicant):

    # converting incoming applicant data into a dataframe
    data = pd.DataFrame([applicant.model_dump()])

    # same encoding and feature engineering used when the model was trained
    data["education"] = data["education"].map({"Not Graduate": 0, "Graduate": 1})
    data["self_employed"] = data["self_employed"].map({"No": 0, "Yes": 1})
    data["total_assets"] = (data["residential_assets_value"] + data["commercial_assets_value"]
                            + data["luxury_assets_value"] + data["bank_asset_value"])
    data["loan_to_income"] = data["loan_amount"] / data["income_annum"]
    data["assets_to_loan"] = data["total_assets"] / data["loan_amount"]

    # keep the columns in the order the model was trained on
    data = data[features]

    # generate a prediction
    prediction = int(model.predict(data)[0])

    # convert prediction into a readable result
    result = "Approved" if prediction == 1 else "Rejected"

    return {
        "prediction": prediction,
        "result": result,
        "loan_to_income": round(float(data["loan_to_income"].iloc[0]), 2),
        "assets_to_loan": round(float(data["assets_to_loan"].iloc[0]), 2)
    }
