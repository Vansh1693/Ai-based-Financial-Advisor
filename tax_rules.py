class TaxCalculator:
    def __init__(self, income: float):
        self.income = income

    def calculate_tax(self):
        """Calculate tax using Indian income tax slabs (simplified new regime 2023-24)"""
        income = self.income
        tax = 0

        # ✅ New regime slabs (FY 2023-24)
        slabs = [
            (0, 300000, 0.0),
            (300000, 600000, 0.05),
            (600000, 900000, 0.10),
            (900000, 1200000, 0.15),
            (1200000, 1500000, 0.20),
            (1500000, float("inf"), 0.30),
        ]

        for lower, upper, rate in slabs:
            if income > lower:
                taxable = min(income, upper) - lower
                tax += taxable * rate

        net_income = income - tax
        return round(tax, 2), round(net_income, 2)
