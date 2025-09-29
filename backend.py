import pandas as pd
from tax_rules import TaxCalculator

# -----------------------
# Load datasets
# -----------------------
def load_datasets():
    user_profile = pd.read_csv("userprofiledata.csv")
    credit_card = pd.read_csv("cctrans.csv")
    mutual_fund1 = pd.read_csv("mutual_funds.csv")
    mutual_fund2 = pd.read_csv("mutual_funds_amfi.csv")

    # Merge mutual fund datasets
    mutual_funds = pd.concat([mutual_fund1, mutual_fund2], ignore_index=True)

    return user_profile, credit_card, mutual_funds


# -----------------------
# Recommendation Logic
# -----------------------
class FinancialAdvisor:
    def __init__(self, user_profile, mutual_funds):
        self.user_profile = user_profile
        self.mutual_funds = mutual_funds

    def get_personalized_recommendations(self, user_data, tax, net_income):
        # Risk profile logic
        if user_data["Risk_Profile"] == "Low":
            funds = ["SBI Bluechip Fund", "ICICI Prudential Liquid Fund"]
            tax_saving = ["PPF", "ELSS (Equity Linked Savings Scheme)"]
            bank_schemes = ["Fixed Deposit", "Recurring Deposit"]
        elif user_data["Risk_Profile"] == "Medium":
            funds = ["HDFC Hybrid Equity Fund", "Axis Balanced Advantage Fund"]
            tax_saving = ["ELSS", "NPS (National Pension Scheme)"]
            bank_schemes = ["Balanced Mutual Funds", "Tax Saver FD"]
        else:  # High risk
            funds = ["Mirae Asset Emerging Bluechip", "Motilal Oswal Nasdaq 100 ETF"]
            tax_saving = ["ELSS", "NPS Tier II", "ULIP"]
            bank_schemes = ["Direct Equity", "Aggressive Mutual Funds"]

        # Goal-based recommendations
        goals = user_data.get("Goals", [])
        goal_suggestions = []
        if "Retirement Planning" in goals:
            goal_suggestions.append("Invest in NPS, PPF, or retirement-focused mutual funds.")
        if "Buy a House" in goals:
            goal_suggestions.append("Start a SIP in real estate mutual funds or consider a home loan plan.")
        if "Child Education" in goals:
            goal_suggestions.append("Invest in Sukanya Samriddhi Yojana or child-focused mutual funds.")
        if "Emergency Fund" in goals:
            goal_suggestions.append("Keep at least 6 months’ expenses in liquid funds or savings account.")
        if "Insurance Coverage" in goals:
            goal_suggestions.append("Buy adequate term insurance and health insurance plans.")

        return {
            "Recommended_Funds": funds,
            "Tax_Saving_Options": tax_saving,
            "Bank_Schemes": bank_schemes,
            "Goal_Based": goal_suggestions
        }

    def _recommend_mutual_funds(self, risk_profile):
        """Filter mutual funds by risk profile (dummy filter now, refine later)"""
        if "Scheme Name" in self.mutual_fund_df.columns:
            funds = self.mutual_fund_df["Scheme Name"].dropna().head(5).tolist()
        elif "name" in self.mutual_fund_df.columns:
            funds = self.mutual_fund_df["name"].dropna().head(5).tolist()
        else:
            funds = ["No mutual fund data available"]

        if risk_profile == "High":
            return funds[:3]
        elif risk_profile == "Medium":
            return funds[1:4]
        else:
            return funds[-3:]
class FinancialAdvisor:
    def __init__(self, user_profile=None, mutual_funds=None):
        self.user_profile = user_profile
        self.mutual_funds = mutual_funds

    def get_personalized_recommendations(self, user_data, tax, net_income):
        """
        Generate personalized recommendations based on risk profile, goals, and income.
        """

        # ---------------- Risk-based Recommendations ----------------
        if user_data["Risk_Profile"] == "Low":
            funds = ["SBI Bluechip Fund", "ICICI Prudential Liquid Fund"]
            tax_saving = ["PPF", "ELSS (Equity Linked Savings Scheme)"]
            bank_schemes = ["Fixed Deposit", "Recurring Deposit"]
        elif user_data["Risk_Profile"] == "Medium":
            funds = ["HDFC Hybrid Equity Fund", "Axis Balanced Advantage Fund"]
            tax_saving = ["ELSS", "NPS (National Pension Scheme)"]
            bank_schemes = ["Balanced Mutual Funds", "Tax Saver FD"]
        else:  # High
            funds = ["Mirae Asset Emerging Bluechip", "Motilal Oswal Nasdaq 100 ETF"]
            tax_saving = ["ELSS", "NPS Tier II", "ULIP"]
            bank_schemes = ["Direct Equity", "Aggressive Mutual Funds"]

        # ---------------- Goal-based Recommendations ----------------
        goals = user_data.get("Goals", [])
        goal_suggestions = []
        if "Retirement Planning" in goals:
            goal_suggestions.append("Invest in NPS, PPF, or retirement-focused mutual funds.")
        if "Buy a House" in goals:
            goal_suggestions.append("Start a SIP in real estate mutual funds or explore home loan plans.")
        if "Child Education" in goals:
            goal_suggestions.append("Invest in Sukanya Samriddhi Yojana or child-focused mutual funds.")
        if "Emergency Fund" in goals:
            goal_suggestions.append("Maintain at least 6 months’ expenses in liquid funds or savings account.")
        if "Insurance Coverage" in goals:
            goal_suggestions.append("Buy adequate term insurance and health insurance plans.")

        # ---------------- Return Structured Output ----------------
        return {
            "Income": user_data["Income"],
            "Expenses": user_data["Expenses"],
            "Tax_Payable": tax,
            "Net_Income": net_income,
            "Recommended_Funds": funds,
            "Tax_Saving_Options": tax_saving,
            "Bank_Schemes": bank_schemes,
            "Goal_Based": goal_suggestions
        }


# -----------------------
# Example run (for testing only)
# -----------------------
if __name__ == "__main__":
    user_profile, credit_card, mutual_funds = load_datasets()
    advisor = FinancialAdvisor(user_profile, mutual_funds)

    # Test for user 0
    rec = advisor.get_recommendations(0)
    print(rec)
