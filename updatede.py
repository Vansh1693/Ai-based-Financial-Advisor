# backend.py
import os
import spacy
import pandas as pd
import re
from typing import Dict, Any, List

# --- Paths ---
BASE = os.path.dirname(__file__) or "."

DATASETS = {
    "user_profile": os.path.join(BASE, "userprofiledata.csv"),
    "credit_card": os.path.join(BASE, "cctrans.csv"),
    "mutual_fund1": os.path.join(BASE, "mutual_funds.csv"),
    "mutual_fund2": os.path.join(BASE, "mutual_funds_amfi.csv"),
}

# --- Safe CSV Loader ---
def _safe_read(path: str) -> pd.DataFrame:
    if not os.path.exists(path):
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except Exception:
        try:
            return pd.read_excel(path)
        except Exception:
            return pd.DataFrame()

# --- Load datasets ---
def load_datasets():
    user_profile = _safe_read(DATASETS["user_profile"])
    credit_card = _safe_read(DATASETS["credit_card"])
    mf1 = _safe_read(DATASETS["mutual_fund1"])
    mf2 = _safe_read(DATASETS["mutual_fund2"])

    # Combine mutual funds
    mutual_funds = pd.concat([mf1, mf2], ignore_index=True, sort=False)
    if "Scheme Name" not in mutual_funds.columns:
        for alt in ("name", "Name", "scheme_name"):
            if alt in mutual_funds.columns:
                mutual_funds["Scheme Name"] = mutual_funds[alt].astype(str)
                break
    mutual_funds["Scheme Name"] = mutual_funds["Scheme Name"].fillna("").astype(str)
    if "NAV" in mutual_funds.columns:
        mutual_funds["_NAV_num"] = pd.to_numeric(mutual_funds["NAV"], errors="coerce").fillna(0.0)
    else:
        mutual_funds["_NAV_num"] = 0.0

    return user_profile, credit_card, mutual_funds

USER_PROFILE_DF, CREDIT_CARD_DF, MUTUAL_FUNDS_DF = load_datasets()

# --- Tax Helper ---
class TaxCalculator:
    def __init__(self, annual_income: float):
        self.income = float(annual_income or 0)

    def tax_slab_label(self) -> str:
        inc = self.income
        if inc <= 250000:
            return "No tax"
        elif inc <= 500000:
            return "5% slab"
        elif inc <= 1000000:
            return "20% slab"
        else:
            return "30% slab"

    def suggested_saving_options(self) -> List[str]:
        return [
            "ELSS Mutual Funds (Sec 80C up to ₹1.5L)",
            "PPF — long-term tax-free returns",
            "NPS (80CCD benefits)",
            "Health insurance (80D)",
            "EPF or Voluntary PF"
        ]

# --- Mutual Fund Recommender ---
def _risk_terms_for(risk: str) -> str:
    r = (risk or "").lower()
    if r == "low":
        return r"debt|liquid|gilt|conservative|overnight"
    if r == "medium":
        return r"balanced|hybrid|multi cap|dynamic|asset"
    if r == "high":
        return r"equity|growth|small cap|mid cap|sector|thematic"
    return r"equity|balanced|debt|growth|hybrid"

def recommend_mutual_funds_by_profile(risk: str, goal: str, horizon: str, top_n: int = 5) -> List[str]:
    mf = MUTUAL_FUNDS_DF.copy()
    if mf.empty:
        return ["Large Cap Fund", "Balanced Fund", "Debt Fund", "ELSS", "Index Fund"][:top_n]

    mask = mf["Scheme Name"].str.lower().str.contains(_risk_terms_for(risk), regex=True, na=False)

    g = (goal or "").lower()
    if "tax" in g:
        mask |= mf["Scheme Name"].str.lower().str.contains("elss|tax saver", regex=True, na=False)
    if "retire" in g:
        mask |= mf["Scheme Name"].str.lower().str.contains("retire|pension|nps", regex=True, na=False)
    if "house" in g or "wealth" in g:
        mask |= mf["Scheme Name"].str.lower().str.contains("growth|equity|index", regex=True, na=False)

    if "short" in (horizon or "").lower():
        mask = mf["Scheme Name"].str.lower().str.contains("liquid|short term|overnight", regex=True, na=False)

    res = mf[mask]
    if res.empty:
        res = mf.sort_values("_NAV_num", ascending=False).head(top_n)
    return res["Scheme Name"].head(top_n).tolist()

# --- Prompt Parser ---

nlp = spacy.load("en_core_web_sm")

def parse_prompt(prompt: str) -> Dict[str, Any]:
    data = {"Age": None, "Income": None, "Expenses": None, "Dependents": 0, "Risk_Profile": "Medium", "Goals": []}
    text = prompt.lower()
    doc = nlp(prompt)

    # --- Age ---
    for ent in doc.ents:
        if ent.label_ == "DATE" or ent.label_ == "CARDINAL":
            if "year" in ent.text.lower():
                try:
                    data["Age"] = int(re.search(r"\d+", ent.text).group())
                    break
                except:
                    pass

    # --- Income ---
    income_match = re.search(r'earn[s]?\s*([\d,]+)', text)
    if income_match:
        income_val = int(income_match.group(1).replace(",", ""))
        if "daily" in text:
            data["Income"] = income_val * 30   # approx monthly
        elif "weekly" in text:
            data["Income"] = income_val * 4
        elif "year" in text or "annual" in text:
            data["Income"] = income_val / 12
        else:
            data["Income"] = income_val

    # --- Expenses ---
    exp_match = re.search(r'spend[s]?\s*([\d,]+)', text)
    if exp_match:
        exp_val = int(exp_match.group(1).replace(",", ""))
        if "daily" in text:
            data["Expenses"] = exp_val * 30
        elif "weekly" in text:
            data["Expenses"] = exp_val * 4
        elif "year" in text or "annual" in text:
            data["Expenses"] = exp_val / 12
        else:
            data["Expenses"] = exp_val

    # --- Dependents ---
    dep_match = re.search(r'(\d+)\s*(kids?|children|dependents?)', text)
    if dep_match:
        data["Dependents"] = int(dep_match.group(1))

    # --- Risk profile ---
    if "low risk" in text or "conservative" in text:
        data["Risk_Profile"] = "Low"
    elif "medium risk" in text or "moderate" in text:
        data["Risk_Profile"] = "Medium"
    elif "high risk" in text or "aggressive" in text:
        data["Risk_Profile"] = "High"

    # --- Goals ---
    goals = []
    if "retire" in text:
        goals.append("Retirement Planning")
    if "house" in text or "home" in text:
        goals.append("Buy a House")
    if "child" in text or "education" in text:
        goals.append("Child Education")
    if "emergency" in text:
        goals.append("Emergency Fund")
    if "insurance" in text or "cover" in text:
        goals.append("Insurance Coverage")
    if "future" in text or "long term" in text or "wealth" in text:
        goals.append("Wealth Creation / Future Planning")
    data["Goals"] = goals

    return data

# --- Full Recommendation ---
def full_recommendation(user_data: Dict[str, Any]) -> Dict[str, Any]:
    age = int(user_data.get("Age") or 0)
    dependents = int(user_data.get("Dependents") or 0)
    risk_capacity = user_data.get("Risk_Profile", "Medium")
    monthly_income = float(user_data.get("Income") or 0)
    monthly_expenses = float(user_data.get("Expenses") or 0)
    goals = user_data.get("Goals", [])

    if monthly_income == 0 and monthly_expenses == 0:
        return {"status": "invalid", "message": "Please provide non-zero income/expenses."}

    if monthly_income <= monthly_expenses:
        return {
            "status": "debt",
            "message": "Expenses exceed or equal income. Reduce debt before investing."
        }

    savings = monthly_income - monthly_expenses
    annual_income = monthly_income * 12
    tax_calc = TaxCalculator(annual_income)
    tax_label = tax_calc.tax_slab_label()
    tax_opts = tax_calc.suggested_saving_options()
    rec_funds = recommend_mutual_funds_by_profile(risk_capacity, " ".join(goals), "long", 5)

    top_funds = []
    if not MUTUAL_FUNDS_DF.empty:
        top_funds = MUTUAL_FUNDS_DF.sort_values("_NAV_num", ascending=False).head(3)["Scheme Name"].tolist()

    return {
        "status": "ok",
        "monthly_savings": savings,
        "annual_income": annual_income,
        "tax_slab": tax_label,
        "tax_saving_options": tax_opts,
        "recommended_schemes": rec_funds,
        "top_funds": top_funds,
        "goals": goals,
        "risk": risk_capacity,
        "dependents": dependents,
        "age": age,
    }
