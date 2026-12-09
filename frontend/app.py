import os

import requests
import streamlit as st
from dotenv import load_dotenv


load_dotenv()

# page configuration
st.set_page_config(
    page_title="Loan Eligibility Predictor",
    page_icon="🏦",
    layout="centered"
)


# API address: from the .env file locally, or from Secrets on Streamlit Cloud
def get_api_url():
    url = os.getenv("API_URL")
    if not url:
        try:
            url = st.secrets["API_URL"]
        except Exception:
            url = None
    return url


API_URL = get_api_url()

if not API_URL:
    st.error("API_URL is missing. Add it to the .env file (local) or to the app's Secrets (Streamlit Cloud).")
    st.stop()

PREDICT_URL = f'{API_URL.rstrip("/")}/predict'


# application heading
st.title("🏦 Loan Eligibility Predictor")

st.write(
    "Enter the applicant's details below to predict "
    "whether the loan application would be approved or rejected."
)


# Applicant information form
with st.form("loan_form"):

    st.subheader("Applicant Information")

    dependents = st.number_input("Number of Dependents", min_value=0, max_value=5, value=2)

    education = st.selectbox("Education", ["Graduate", "Not Graduate"])

    self_employed = st.selectbox("Self-employed", ["No", "Yes"])

    cibil = st.slider("CIBIL (Credit) Score", min_value=300, max_value=900, value=700)

    st.subheader("Loan Details")

    income = st.number_input("Annual Income", min_value=100000.0, value=5000000.0,
                             step=100000.0, format="%.0f")

    loan_amount = st.number_input("Loan Amount", min_value=100000.0, value=10000000.0,
                                  step=100000.0, format="%.0f")

    loan_term = st.slider("Loan Term (years)", min_value=2, max_value=20, value=10)

    st.subheader("Assets")

    residential = st.number_input("Residential Assets Value", min_value=0.0, value=5000000.0,
                                  step=100000.0, format="%.0f")

    commercial = st.number_input("Commercial Assets Value", min_value=0.0, value=3000000.0,
                                 step=100000.0, format="%.0f")

    luxury = st.number_input("Luxury Assets Value", min_value=0.0, value=8000000.0,
                             step=100000.0, format="%.0f")

    bank = st.number_input("Bank Assets Value", min_value=0.0, value=4000000.0,
                           step=100000.0, format="%.0f")

    submitted = st.form_submit_button("Check Eligibility")


# Send information to the API
if submitted:

    applicant_data = {
        "no_of_dependents": dependents,
        "education": education,
        "self_employed": self_employed,
        "income_annum": income,
        "loan_amount": loan_amount,
        "loan_term": loan_term,
        "cibil_score": cibil,
        "residential_assets_value": residential,
        "commercial_assets_value": commercial,
        "luxury_assets_value": luxury,
        "bank_asset_value": bank
    }

    try:

        with st.spinner("Getting prediction..."):

            response = requests.post(
                PREDICT_URL,
                json=applicant_data,
                timeout=60
            )

            response.raise_for_status()

            result = response.json()

        st.subheader("Prediction Result")

        if result["prediction"] == 1:
            st.success("The model predicts that this loan application would be **approved**.")
        else:
            st.error("The model predicts that this loan application would be **rejected**.")

        st.metric("Loan-to-income ratio", f"{result['loan_to_income']:.2f}x")
        st.metric("Assets-to-loan ratio", f"{result['assets_to_loan']:.2f}x")

        st.caption("Learning project only. Not for real lending decisions.")

    except requests.exceptions.RequestException as error:

        st.error(f"Could not connect to the prediction API: {error}")
