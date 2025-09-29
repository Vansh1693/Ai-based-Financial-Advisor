import re
from typing import Dict, List, Tuple, Optional

import streamlit as st

# Try to import your backend if it's available in the project.
# The UI will gracefully fall back if these imports fail.
try:
    from backend import FinancialAdvisor, load_datasets  # type: ignore
    from tax_rules import TaxCalculator  # type: ignore
    BACKEND_AVAILABLE = True
except Exception:
    BACKEND_AVAILABLE = False
    FinancialAdvisor = None  # type: ignore
    load_datasets = None  # type: ignore
    TaxCalculator = None  # type: ignore


# ---------------------------
# Minimal inline styles
# ---------------------------
# - Keep inputs white with black text
# - Subtle hover/transition on cards
# - Avoid gradients and emojis
st.markdown(
    """
    <style>
      /* Page spacing */
      .main > div { padding-top: 1rem; padding-bottom: 2rem; }

      /* Headings and text balance */
      h1, h2, h3 { letter-spacing: -0.02em; }
      p, li { line-height: 1.6; }

      /* White input boxes with black text */
      textarea, input[type="text"], input[type="number"], select {
        background: #ffffff !important;
        color: #111111 !important;
        border: 1px solid #E5E7EB !important; /* neutral-200 */
        border-radius: 10px !important;
      }
      textarea::placeholder, input::placeholder { color: #6B7280 !important; }

      /* Button polish */
      .stButton > button {
        border-radius: 10px;
        border: 1px solid #11182710;
        transition: background 160ms ease, transform 160ms ease, box-shadow 160ms ease;
      }
      .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.10);
      }

      /* Card styles */
      .card {
        border: 1px solid #E5E7EB; /* neutral-200 */
        border-radius: 14px;
        padding: 1rem 1.1rem;
        background: #ffffff;
        color: #111827;
        transition: box-shadow 200ms ease, transform 200ms ease, border-color 200ms ease;
      }
      .card:hover {
        box-shadow: 0 10px 30px rgba(0,0,0,0.08);
        transform: translateY(-2px);
        border-color: #D1D5DB; /* neutral-300 */
      }

      /* Section title chip */
      .chip {
        display: inline-block;
        padding: 0.25rem 0.6rem;
        border-radius: 9999px;
        font-size: 0.72rem;
        font-weight: 600;
        border: 1px solid #E5E7EB;
        color: #111827;
        background: #F9FAFB;
      }

      /* Status badges */
      .badge {
        display: inline-block;
        padding: 0.25rem 0.55rem;
        border-radius: 9999px;
        font-size: 0.72rem;
        font-weight: 600;
      }
      .badge.ok { background:#E6F9F2; color:#065F46; border:1px solid #34D39955; }
      .badge.warn { background:#FEF2F2; color:#991B1B; border:1px solid #FCA5A555; }

      /* Lists inside cards */
      .card ul { margin: 0.25rem 0 0.5rem 1.1rem; }
      .card li { margin: 0.15rem 0; }

      /* Metric row spacing */
      .metric { font-size: 0.85rem; color:#374151; margin-bottom:0.35rem; }
      .metric .value { font-size: 1.15rem; font-weight: 700; color:#111827; }

      /* Links muted */
      a { color:#0EA5E9; text-decoration: none; }
      a:hover { text-decoration: underline; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------
# Helpers: Parsing & Money
# ---------------------------
INR_SCALE_WORDS = {
    "k": 1_000,
    "K": 1_000,
    "thousand": 1_000,
    "l": 100_000,
    "L": 100_000,
    "lakh": 100_000,
    "lakhs": 100_000,
    "cr": 10_000_000,
    "crore": 10_000_000,
    "crores": 10_000_000,
}


def parse_money(text: str) -> Optional[float]:
    """
    Parse amounts like 50k, 1.2L, 2 lakh, 1.5 cr, ₹80,000, 80000 etc.
    Returns amount as float in INR units.
    """
    text = text.replace(",", " ")
    money_pattern = re.compile(
        r"(?:₹|\bRs\.?\b|\bINR\b)?\s*"
        r"([0-9]+(?:\.[0-9]+)?)\s*"
        r"(k|thousand|l|lakh|lakhs|L|cr|crore|crores)?",
        re.IGNORECASE,
    )
    m = money_pattern.search(text)
    if not m:
        return None
    value = float(m.group(1))
    scale = m.group(2)
    if scale:
        scale = scale.lower()
        value *= INR_SCALE_WORDS.get(scale, 1)
    return value


def find_context_amount(text: str, keys: List[str]) -> Optional[float]:
    """
    Look for an amount near any of the keywords, else fallback to first amount.
    """
    for key in keys:
        # window around keyword
        pattern = re.compile(rf"{key}.{{0,30}}", re.IGNORECASE)
        for s in pattern.findall(text):
            amt = parse_money(s)
            if amt is not None:
                return amt
    # fallback
    return parse_money(text)


def parse_risk(text: str) -> str:
    if re.search(r"\b(low|conservative)\b", text, re.I):
        return "Low"
    if re.search(r"\b(medium|moderate)\b", text, re.I):
        return "Medium"
    if re.search(r"\b(high|aggressive)\b", text, re.I):
        return "High"
    return "Medium"


GOAL_MAP = {
    "retire": "Retirement Planning",
    "retirement": "Retirement Planning",
    "house": "Buy a House",
    "home": "Buy a House",
    "education": "Child Education",
    "college": "Child Education",
    "school": "Child Education",
    "emergency": "Emergency Fund",
    "insurance": "Insurance Coverage",
    "health": "Insurance Coverage",
}


def parse_goals(text: str) -> List[str]:
    found = set()
    for k, v in GOAL_MAP.items():
        if re.search(rf"\b{k}\b", text, re.I):
            found.add(v)
    return sorted(found)


def monthly_from_text(text: str) -> bool:
    return bool(re.search(r"\b(per\s*month|monthly|/mo|pm)\b", text, re.I))


def compute_tax_default(annual_income: float) -> float:
    """
    Fallback tax calculator (simple slab, illustrative only).
    """
    slabs: List[Tuple[float, float]] = [
        (300000, 0.0),
        (700000, 0.05),
        (1000000, 0.10),
        (1500000, 0.15),
        (float("inf"), 0.20),
    ]
    tax = 0.0
    prev = 0.0
    for limit, rate in slabs:
        taxable = max(0.0, min(annual_income, limit) - prev)
        if taxable > 0:
            tax += taxable * rate
        if annual_income <= limit:
            break
        prev = limit
    return tax


def parse_prompt_to_user_data(prompt: str) -> Dict:
    """
    Parse natural language prompt to structured user_data expected by backend.
    - Detects income & expenses and whether values are monthly or annual
    - Derives risk profile and goals
    """
    income_amt = find_context_amount(prompt, ["income", "earn", "salary", "revenue"])
    expense_amt = find_context_amount(prompt, ["expense", "spend", "outflow", "cost"])
    risk = parse_risk(prompt)
    goals = parse_goals(prompt)

    monthly_context = monthly_from_text(prompt)
    user = {
        "Income": float(income_amt) if income_amt is not None else 0.0,
        "Expenses": float(expense_amt) if expense_amt is not None else 0.0,
        "Risk_Profile": risk,
        "Goals": goals,
        "is_monthly": monthly_context,
    }
    return user


# ---------------------------
# Backend facade
# ---------------------------
def get_backend():
    advisor = None
    tax_calc = None

    if BACKEND_AVAILABLE:
        try:
            up, cc, mf = load_datasets()  # pylint: disable=unused-variable
            advisor = FinancialAdvisor(user_profile=up, mutual_funds=mf)  # type: ignore
        except Exception:
            # If datasets aren't present, still try to instantiate with None
            try:
                advisor = FinancialAdvisor(user_profile=None, mutual_funds=None)  # type: ignore
            except Exception:
                advisor = None

        try:
            tax_calc = TaxCalculator()  # type: ignore
        except Exception:
            tax_calc = None

    return advisor, tax_calc


def calculate_tax(annual_income: float, tax_calc) -> float:
    if annual_income <= 0:
        return 0.0
    try:
        if tax_calc is not None:
            # Expecting a method like calculate_tax on provided TaxCalculator
            return float(tax_calc.calculate_tax(annual_income))  # type: ignore
    except Exception:
        pass
    return compute_tax_default(annual_income)


# ---------------------------
# UI
# ---------------------------
st.title("AI-Powered Financial Advisor")
st.markdown("Enter your details in plain English to get personalized financial, tax, and investment advice.")

# Prompt input (white background, black text via CSS above)
example = "I am 30, earn ₹80k monthly, spend 45k, medium risk, want retirement planning and emergency fund."
prompt = st.text_area(
    "Enter your financial details (e.g., 'I am 30, earn ₹80k monthly, spend 45k, medium risk, want retirement planning'):",
    value="",
    height=120,
    placeholder=example,
)

with st.expander("Optional: Adjust parsed values manually"):
    c1, c2 = st.columns(2)
    with c1:
        manual_income = st.text_input("Income (e.g., 80k, 12 L, 15,00,000)", value="")
        manual_risk = st.selectbox("Risk profile", ["Low", "Medium", "High"], index=1)
    with c2:
        manual_expense = st.text_input("Expenses (e.g., 45k, 5 L, 7,50,000)", value="")
        manual_goals = st.multiselect(
            "Goals",
            options=[
                "Retirement Planning",
                "Buy a House",
                "Child Education",
                "Emergency Fund",
                "Insurance Coverage",
            ],
        )
    manual_is_monthly = st.selectbox("Are the above values monthly or annual?", ["Monthly", "Annual"], index=0)

st.write("")  # small gap
run = st.button("Get Recommendations")

if run:
    with st.spinner("Analyzing your profile..."):
        # Parse prompt to structured data
        user = parse_prompt_to_user_data(prompt)

        # Apply manual overrides
        if manual_income.strip():
            parsed_income = parse_money(manual_income)
            if parsed_income is not None:
                user["Income"] = parsed_income
        if manual_expense.strip():
            parsed_expense = parse_money(manual_expense)
            if parsed_expense is not None:
                user["Expenses"] = parsed_expense
        user["Risk_Profile"] = manual_risk or user["Risk_Profile"]
        if manual_goals:
            user["Goals"] = manual_goals
        if manual_is_monthly:
            user["is_monthly"] = manual_is_monthly.lower().startswith("month")

        # Units handling for tax & net calculations
        income = float(user.get("Income", 0.0))
        expenses = float(user.get("Expenses", 0.0))
        is_monthly = bool(user.get("is_monthly", True))

        if not is_monthly:
            # Convert annual to monthly for UI metrics, but compute tax on annual
            income_mo = income / 12.0
            expenses_mo = expenses / 12.0
            annual_income = income
        else:
            income_mo = income
            expenses_mo = expenses
            annual_income = income_mo * 12.0

        advisor, tax_calc = get_backend()
        total_tax = calculate_tax(annual_income, tax_calc)
        monthly_tax = total_tax / 12.0

        net_income_mo = income_mo - expenses_mo - max(0.0, monthly_tax)
        in_debt = income_mo < expenses_mo

        # Prepare payload for backend
        payload = {
            "Income": round(income_mo, 2),
            "Expenses": round(expenses_mo, 2),
            "Risk_Profile": user.get("Risk_Profile", "Medium"),
            "Goals": user.get("Goals", []),
        }

        # Get backend recommendations if possible
        rec = {
            "Income": payload["Income"],
            "Expenses": payload["Expenses"],
            "Tax_Payable": round(monthly_tax, 2),
            "Net_Income": round(net_income_mo, 2),
            "Recommended_Funds": [],
            "Tax_Saving_Options": [],
            "Bank_Schemes": [],
            "Goal_Based": [],
        }
        if advisor is not None:
            try:
                rec = advisor.get_personalized_recommendations(
                    payload, round(monthly_tax, 2), round(net_income_mo, 2)
                )
                # Ensure core metrics present
                rec["Income"] = payload["Income"]
                rec["Expenses"] = payload["Expenses"]
                rec["Tax_Payable"] = round(monthly_tax, 2)
                rec["Net_Income"] = round(net_income_mo, 2)
            except Exception:
                pass

        # Debt-first recommendations if applicable
        debt_recs: List[str] = []
        if in_debt:
            debt_recs = [
                "Prioritize a realistic budget: cap non-essentials and set weekly spend limits.",
                "Build a small emergency buffer (1–2 months) in a high-liquidity instrument before investing.",
                "Consider consolidating high-interest debt and automate fixed repayments.",
                "Negotiate recurring bills (rent, subscriptions, utilities) and explore secondary income.",
            ]
            # If debt, de-emphasize aggressive investments
            rec["Recommended_Funds"] = [
                f for f in rec.get("Recommended_Funds", []) if "Aggressive" not in f
            ]

        # ------------- OUTPUT UI -------------
        st.write("")
        colA, colB, colC, colD = st.columns(4)
        with colA:
            st.markdown('<div class="card"><div class="metric">Monthly Income</div>'
                        f'<div class="value">₹{rec["Income"]:,.0f}</div></div>', unsafe_allow_html=True)
        with colB:
            st.markdown('<div class="card"><div class="metric">Monthly Expenses</div>'
                        f'<div class="value">₹{rec["Expenses"]:,.0f}</div></div>', unsafe_allow_html=True)
        with colC:
            st.markdown('<div class="card"><div class="metric">Monthly Tax</div>'
                        f'<div class="value">₹{rec["Tax_Payable"]:,.0f}</div></div>', unsafe_allow_html=True)
        with colD:
            st.markdown('<div class="card"><div class="metric">Net (after tax)</div>'
                        f'<div class="value">₹{rec["Net_Income"]:,.0f}</div></div>', unsafe_allow_html=True)

        # Status badge
        st.write("")
        if in_debt:
            st.markdown('<span class="badge warn">Debt detected: expenses exceed income</span>', unsafe_allow_html=True)
        else:
            st.markdown('<span class="badge ok">Healthy: positive monthly surplus</span>', unsafe_allow_html=True)

        st.write("")

        # Recommendation sections
        def section(title: str, items: List[str]):
            if not items:
                return
            st.markdown(f'<div class="chip">{title}</div>', unsafe_allow_html=True)
            st.markdown(
                '<div class="card">' + "<ul>" + "".join([f"<li>{i}</li>" for i in items]) + "</ul></div>",
                unsafe_allow_html=True,
            )
            st.write("")

        if in_debt:
            st.markdown(f'<div class="chip">Immediate Actions</div>', unsafe_allow_html=True)
            st.markdown(
                '<div class="card"><p style="margin:0 0 .4rem 0; font-weight:600;">You are in debt</p>'
                '<p style="margin:.1rem 0 .6rem 0; color:#374151;">Your reported expenses are higher than your income. '
                'Focus on stabilizing cash flow before aggressive investing.</p>'
                + "<ul>" + "".join([f"<li>{i}</li>" for i in debt_recs]) + "</ul></div>",
                unsafe_allow_html=True,
            )
            st.write("")

        section("Recommended Funds", rec.get("Recommended_Funds", []))
        section("Tax-Saving Options", rec.get("Tax_Saving_Options", []))
        section("Bank / Safer Schemes", rec.get("Bank_Schemes", []))
        section("Goal-based Advice", rec.get("Goal_Based", []))

        # Lightweight rationale card
        rationale: List[str] = []
        if in_debt:
            rationale.append("Allocate the majority of surplus to reduce outstanding high-interest debt.")
            rationale.append("Maintain liquidity until at least 1–2 months of runway is secured.")
        else:
            rationale.append("Distribute surplus across goals while respecting your risk profile.")
        if payload.get("Goals"):
            rationale.append(f"Primary goals recognized: {', '.join(payload['Goals'])}.")

        st.markdown(f'<div class="chip">Planner Notes</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="card">' + "<ul>" + "".join([f"<li>{i}</li>" for i in rationale]) + "</ul></div>",
            unsafe_allow_html=True,
        )
