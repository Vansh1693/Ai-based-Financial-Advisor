import streamlit as st
import pandas as pd
from typing import Dict, List, Any

# Mock backend classes since we don't have the actual backend files
class TaxCalculator:
    def __init__(self, annual_income: float):
        self.annual_income = annual_income
    
    def calculate_tax(self) -> tuple:
        # Simplified tax calculation for demo
        if self.annual_income <= 250000:
            tax = 0
        elif self.annual_income <= 500000:
            tax = (self.annual_income - 250000) * 0.05
        elif self.annual_income <= 1000000:
            tax = 12500 + (self.annual_income - 500000) * 0.20
        else:
            tax = 112500 + (self.annual_income - 1000000) * 0.30
        
        net_income = self.annual_income - tax
        return tax, net_income

class FinancialAdvisor:
    def get_personalized_recommendations(self, user_data: Dict, tax: float, net_income: float) -> Dict:
        # Mock recommendations based on user profile
        recommendations = {
            "Recommended_Funds": [],
            "Tax_Saving_Options": [],
            "Bank_Schemes": [],
            "Goal_Based": []
        }
        
        risk_profile = user_data.get("Risk_Profile", "Medium")
        goals = user_data.get("Goals", [])
        
        # Fund recommendations based on risk profile
        if risk_profile == "Low":
            recommendations["Recommended_Funds"] = [
                "SBI Bluechip Fund",
                "HDFC Top 100 Fund",
                "ICICI Prudential Bluechip Fund"
            ]
        elif risk_profile == "Medium":
            recommendations["Recommended_Funds"] = [
                "Axis Bluechip Fund",
                "Mirae Asset Large Cap Fund",
                "Nippon India Large Cap Fund"
            ]
        else:
            recommendations["Recommended_Funds"] = [
                "SBI Small Cap Fund",
                "Axis Small Cap Fund",
                "DSP Small Cap Fund"
            ]
        
        # Tax saving options
        recommendations["Tax_Saving_Options"] = [
            "ELSS Mutual Funds",
            "PPF (Public Provident Fund)",
            "NSC (National Savings Certificate)",
            "Tax Saver FD"
        ]
        
        # Bank schemes
        recommendations["Bank_Schemes"] = [
            "SBI Recurring Deposit",
            "HDFC Fixed Deposit",
            "ICICI Systematic Investment Plan"
        ]
        
        # Goal-based recommendations
        if "Retirement Planning" in goals:
            recommendations["Goal_Based"].append("Start NPS for retirement corpus")
        if "Buy a House" in goals:
            recommendations["Goal_Based"].append("Consider home loan pre-approval")
        if "Child Education" in goals:
            recommendations["Goal_Based"].append("Invest in child education plans")
        if "Emergency Fund" in goals:
            recommendations["Goal_Based"].append("Maintain 6-month expense emergency fund")
        if "Insurance Coverage" in goals:
            recommendations["Goal_Based"].append("Get term life insurance")
        
        return recommendations

# Streamlit Configuration
st.set_page_config(
    page_title="Financial Advisor",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for minimal and aesthetic design
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    .stApp {
        font-family: 'Inter', sans-serif;
        background: #ADD8E6;
    }
    
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #6b7280;
        text-align: center;
        margin-bottom: 0.5rem;
        letter-spacing: -0.02em;
    }
    
    .sub-header {
        font-size: 1.1rem;
        color: #6b7280;
        text-align: center;
        margin-bottom: 3rem;
        font-weight: 400;
    }
    
    .section-title {
        font-size: 1.25rem;
        font-weight: 600;
        color: #374151;
        margin-bottom: 1.5rem;
        padding-bottom: 0.5rem;
    }
    
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
        border: 1px solid #e5e7eb;
        transition: all 0.2s ease;
        margin-bottom: 1rem;
    }
    
    .metric-card:hover {
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        transform: translateY(-2px);
    }
    
    .metric-value {
        font-size: 1.5rem;
        font-weight: 700;
        color: #059669;
        margin-bottom: 0.25rem;
    }
    
    .metric-label {
        font-size: 0.875rem;
        color: #6b7280;
        font-weight: 500;
    }
    
    .recommendation-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
        border: 1px solid #e5e7eb;
        margin-bottom: 1.5rem;
        transition: all 0.2s ease;
    }
    
    .recommendation-card:hover {
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }
    
    .recommendation-title {
        font-size: 1.1rem;
        font-weight: 600;
        color: #1f2937;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
    }
    
    .recommendation-item {
        background: #f9fafb;
        padding: 0.75rem 1rem;
        border-radius: 8px;
        margin-bottom: 0.5rem;
        border-left: 3px;
        font-size: 0.9rem;
        color: #374151;
        transition: all 0.2s ease;
    }
    
    .recommendation-item:hover {
        background: #ADD8E6;
        transform: translateX(4px);
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #3b82f6, #1d4ed8);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.2s ease;
        width: 100%;
        margin-top: 1rem;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
    }
    
    .input-section {
        background: white;
        padding: 0.1rem;
        border-radius: 12px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
        border: 1px solid #e5e7eb;
        margin-bottom: 2rem;
    }
    
    .stSelectbox > div > div {
        border-radius: 8px;
        border: 1px solid #d1d5db;
    }
    
    .stNumberInput > div > div > input {
        border-radius: 8px;
        border: 1px solid #d1d5db;
    }
    
    .stMultiSelect > div > div {
        border-radius: 8px;
        border: 1px solid #d1d5db;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<h1 class="main-header">Financial Advisor</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Get personalized financial recommendations tailored to your profile and goals</p>', unsafe_allow_html=True)

# Input Section
with st.container():
    st.markdown('<div class="input-section">', unsafe_allow_html=True)
    st.markdown('<h3 class="section-title">Personal Information</h3>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        age = st.number_input("Age", min_value=18, max_value=100, step=1)
        income = st.number_input("Monthly Income (₹)", min_value=0, step=1000)
    
    with col2:
        expenses = st.number_input("Monthly Expenses (₹)", min_value=0, step=1000)
        dependents = st.number_input("Dependents", min_value=0, max_value=10, step=1)
    
    with col3:
        city_tier = st.selectbox("City Tier", ["Tier_1", "Tier_2", "Tier_3"])
        risk_profile = st.selectbox("Risk Taking Capacity", ["Low", "Medium", "High"])
    
    st.markdown('<h3 class="section-title">Financial Goals</h3>', unsafe_allow_html=True)
    goals = st.multiselect(
        "Select your financial goals",
        ["Retirement Planning", "Buy a House", "Child Education", "Emergency Fund", "Insurance Coverage"],
    )
    
    st.markdown('</div>', unsafe_allow_html=True)
    

# Generate Recommendations Button
if st.button("Generate Recommendations"):
    # Calculate tax
    tax_calc = TaxCalculator(income * 12)
    tax, net_income = tax_calc.calculate_tax()
    
    # Create user data
    user_data = {
        "Age": age,
        "Income": income,
        "Expenses": expenses,
        "Dependents": dependents,
        "City_Tier": city_tier,
        "Risk_Profile": risk_profile,
        "Goals": goals
    }
    
    # Get recommendations
    advisor = FinancialAdvisor()
    recommendations = advisor.get_personalized_recommendations(user_data, tax, net_income)
    
    # Display Financial Summary
    st.markdown('<h3 class="section-title">Financial Summary</h3>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f'''
        <div class="metric-card">
            <div class="metric-value">₹{income:,}</div>
            <div class="metric-label">Monthly Income</div>
        </div>
        ''', unsafe_allow_html=True)
    
    with col2:
        st.markdown(f'''
        <div class="metric-card">
            <div class="metric-value">₹{expenses:,}</div>
            <div class="metric-label">Monthly Expenses</div>
        </div>
        ''', unsafe_allow_html=True)
    
    with col3:
        st.markdown(f'''
        <div class="metric-card">
            <div class="metric-value">₹{tax:,.0f}</div>
            <div class="metric-label">Annual Tax</div>
        </div>
        ''', unsafe_allow_html=True)
    
    with col4:
        st.markdown(f'''
        <div class="metric-card">
            <div class="metric-value">₹{net_income:,.0f}</div>
            <div class="metric-label">Net Annual Income</div>
        </div>
        ''', unsafe_allow_html=True)
    
    # Display Recommendations
    st.markdown('<h3 class="section-title">Personalized Recommendations</h3>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Investment Funds
        st.markdown(f'''
        <div class="recommendation-card">
            <div class="recommendation-title">Investment Funds</div>
            {"".join([f'<div class="recommendation-item">{fund}</div>' for fund in recommendations["Recommended_Funds"]])}
        </div>
        ''', unsafe_allow_html=True)
        
        # Bank Schemes
        st.markdown(f'''
        <div class="recommendation-card">
            <div class="recommendation-title">Bank Schemes</div>
            {"".join([f'<div class="recommendation-item">{scheme}</div>' for scheme in recommendations["Bank_Schemes"]])}
        </div>
        ''', unsafe_allow_html=True)
    
    with col2:
        # Tax Saving Options
        st.markdown(f'''
        <div class="recommendation-card">
            <div class="recommendation-title">Tax Saving Options</div>
            {"".join([f'<div class="recommendation-item">{option}</div>' for option in recommendations["Tax_Saving_Options"]])}
        </div>
        ''', unsafe_allow_html=True)
        
        # Goal-based Suggestions
        if recommendations["Goal_Based"]:
            st.markdown(f'''
            <div class="recommendation-card">
                <div class="recommendation-title">Goal-based Suggestions</div>
                {"".join([f'<div class="recommendation-item">{suggestion}</div>' for suggestion in recommendations["Goal_Based"]])}
            </div>
            ''', unsafe_allow_html=True)
