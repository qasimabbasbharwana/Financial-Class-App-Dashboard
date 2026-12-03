
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Investment Robo Advisor",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
    .main {
        background-color: #f7f9fc;
    }

    .block-container {
        padding-top: 2rem;
    }

    .metric-card {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #e5e7eb;
    }

    h1, h2, h3 {
        color: #17365d;
    }

    .disclaimer {
        background-color: #fff3cd;
        padding: 15px;
        border-radius: 8px;
        color: #664d03;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# INVESTMENT ASSUMPTIONS
# --------------------------------------------------

ASSETS = {
    "Equities": {
        "return": 0.10,
        "volatility": 0.20,
        "color": "#2563eb"
    },
    "Bonds": {
        "return": 0.06,
        "volatility": 0.07,
        "color": "#16a34a"
    },
    "Gold": {
        "return": 0.07,
        "volatility": 0.15,
        "color": "#eab308"
    },
    "Cash": {
        "return": 0.035,
        "volatility": 0.01,
        "color": "#64748b"
    }
}

RISK_PROFILES = {
    "Conservative": {
        "Equities": 20,
        "Bonds": 50,
        "Gold": 15,
        "Cash": 15
    },
    "Moderate": {
        "Equities": 45,
        "Bonds": 30,
        "Gold": 15,
        "Cash": 10
    },
    "Aggressive": {
        "Equities": 70,
        "Bonds": 10,
        "Gold": 15,
        "Cash": 5
    }
}

# --------------------------------------------------
# PORTFOLIO CALCULATION
# --------------------------------------------------

def create_portfolio(risk_profile, investment_horizon):

    allocation = RISK_PROFILES[risk_profile].copy()

    # Adjust portfolio based on investment horizon
    if investment_horizon < 3:
        allocation["Equities"] -= 10
        allocation["Bonds"] += 5
        allocation["Cash"] += 5

    elif investment_horizon < 7:
        allocation["Equities"] -= 5
        allocation["Bonds"] += 5

    elif investment_horizon >= 10:
        allocation["Equities"] += 5
        allocation["Cash"] -= 5

    # Normalize allocation to 100%
    total = sum(allocation.values())

    allocation = {
        asset: percentage / total * 100
        for asset, percentage in allocation.items()
    }

    return allocation


def calculate_expected_return(allocation):

    expected_return = sum(
        allocation[asset] / 100 * ASSETS[asset]["return"]
        for asset in allocation
    )

    return expected_return


def calculate_portfolio_risk(allocation):

    weights = np.array([
        allocation[asset] / 100
        for asset in ASSETS
    ])

    volatilities = np.array([
        ASSETS[asset]["volatility"]
        for asset in ASSETS
    ])

    # Simplified correlation assumptions
    correlation = np.full((4, 4), 0.25)
    np.fill_diagonal(correlation, 1.0)

    covariance = np.outer(volatilities, volatilities) * correlation

    portfolio_volatility = np.sqrt(
        weights @ covariance @ weights
    )

    return portfolio_volatility


def project_investment(
    initial_amount,
    monthly_contribution,
    annual_return,
    years
):

    monthly_return = (1 + annual_return) ** (1 / 12) - 1

    balance = initial_amount

    projection = [{
        "Year": 0,
        "Portfolio Value": balance,
        "Total Invested": balance
    }]

    total_invested = initial_amount

    for month in range(1, years * 12 + 1):

        balance *= (1 + monthly_return)
        balance += monthly_contribution

        total_invested += monthly_contribution

        if month % 12 == 0:

            projection.append({
                "Year": month // 12,
                "Portfolio Value": balance,
                "Total Invested": total_invested
            })

    return pd.DataFrame(projection)


def get_risk_label(volatility):

    if volatility < 0.08:
        return "Low"

    elif volatility < 0.13:
        return "Moderate"

    else:
        return "High"


# --------------------------------------------------
# APPLICATION HEADER
# --------------------------------------------------

st.title("📈 Investment Robo Advisor")

st.markdown(
    "### Smart Portfolio Allocation and Investment Planning"
)

st.write(
    "Build an illustrative investment portfolio based on "
    "your investment amount, risk tolerance, and financial goals."
)

st.divider()


# --------------------------------------------------
# SIDEBAR: INVESTOR INFORMATION
# --------------------------------------------------

st.sidebar.header("👤 Investor Profile")

currency = st.sidebar.selectbox(
    "Select Currency",
    ["PKR", "USD", "EUR", "GBP", "INR"]
)

investment_amount = st.sidebar.number_input(
    "Initial Investment Amount",
    min_value=100.0,
    value=100000.0,
    step=10000.0
)

monthly_contribution = st.sidebar.number_input(
    "Monthly Investment Contribution",
    min_value=0.0,
    value=10000.0,
    step=1000.0
)

risk_profile = st.sidebar.selectbox(
    "Risk Tolerance",
    ["Conservative", "Moderate", "Aggressive"]
)

investment_horizon = st.sidebar.slider(
    "Investment Horizon (Years)",
    min_value=1,
    max_value=30,
    value=10
)

st.sidebar.divider()

st.sidebar.caption(
    "This prototype uses hypothetical asset-class "
    "returns and volatility assumptions."
)


# --------------------------------------------------
# INVESTMENT PORTFOLIO GENERATION
# --------------------------------------------------

allocation = create_portfolio(
    risk_profile,
    investment_horizon
)

expected_return = calculate_expected_return(allocation)

portfolio_risk = calculate_portfolio_risk(allocation)

risk_label = get_risk_label(portfolio_risk)

projected_data = project_investment(
    investment_amount,
    monthly_contribution,
    expected_return,
    investment_horizon
)

final_value = projected_data.iloc[-1]["Portfolio Value"]

total_invested = projected_data.iloc[-1]["Total Invested"]

estimated_gain = final_value - total_invested


# --------------------------------------------------
# KEY PERFORMANCE INDICATORS
# --------------------------------------------------

st.subheader("📊 Investment Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Initial Investment",
    f"{currency} {investment_amount:,.0f}"
)

col2.metric(
    "Expected Annual Return",
    f"{expected_return * 100:.2f}%"
)

col3.metric(
    "Estimated Portfolio Risk",
    f"{portfolio_risk * 100:.2f}%"
)

col4.metric(
    "Risk Classification",
    risk_label
)

st.divider()


# --------------------------------------------------
# PORTFOLIO ALLOCATION
# --------------------------------------------------

st.subheader("🥧 Recommended Portfolio Allocation")

allocation_df = pd.DataFrame({
    "Asset Class": list(allocation.keys()),
    "Allocation (%)": list(allocation.values())
})

allocation_df["Investment Amount"] = (
    allocation_df["Allocation (%)"] / 100
    * investment_amount
)

allocation_df["Monthly Contribution"] = (
    allocation_df["Allocation (%)"] / 100
    * monthly_contribution
)

col1, col2 = st.columns([1.2, 1])

with col1:

    fig = px.pie(
        allocation_df,
        values="Allocation (%)",
        names="Asset Class",
        hole=0.45,
        color="Asset Class",
        color_discrete_map={
            asset: ASSETS[asset]["color"]
            for asset in ASSETS
        }
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    fig.update_layout(
        height=400,
        showlegend=True,
        margin=dict(t=20, b=20, l=20, r=20)
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    st.markdown("#### Allocation Details")

    display_df = allocation_df.copy()

    display_df["Allocation (%)"] = (
        display_df["Allocation (%)"].map(
            lambda x: f"{x:.1f}%"
        )
    )

    display_df["Investment Amount"] = (
        display_df["Investment Amount"].map(
            lambda x: f"{currency} {x:,.0f}"
        )
    )

    display_df["Monthly Contribution"] = (
        display_df["Monthly Contribution"].map(
            lambda x: f"{currency} {x:,.0f}"
        )
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

st.divider()


# --------------------------------------------------
# INVESTMENT GROWTH PROJECTION
# --------------------------------------------------

st.subheader("📈 Long-Term Investment Projection")

st.caption(
    "Projection assumes a constant annual expected return, "
    "monthly compounding, and contributions at month-end."
)

fig_growth = go.Figure()

fig_growth.add_trace(
    go.Scatter(
        x=projected_data["Year"],
        y=projected_data["Portfolio Value"],
        mode="lines+markers",
        name="Projected Portfolio Value",
        line=dict(color="#2563eb", width=3),
        fill="tozeroy"
    )
)

fig_growth.add_trace(
    go.Scatter(
        x=projected_data["Year"],
        y=projected_data["Total Invested"],
        mode="lines",
        name="Total Amount Invested",
        line=dict(color="#16a34a", width=2, dash="dash")
    )
)

fig_growth.update_layout(
    xaxis_title="Investment Years",
    yaxis_title=f"Portfolio Value ({currency})",
    hovermode="x unified",
    height=450,
    legend=dict(orientation="h", y=1.1)
)

st.plotly_chart(
    fig_growth,
    use_container_width=True
)


# --------------------------------------------------
# FUTURE INVESTMENT VALUE
# --------------------------------------------------

st.subheader("💰 Projected Investment Results")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Projected Portfolio Value",
    f"{currency} {final_value:,.0f}"
)

col2.metric(
    "Total Contributions",
    f"{currency} {total_invested:,.0f}"
)

col3.metric(
    "Illustrative Investment Gain",
    f"{currency} {estimated_gain:,.0f}"
)


# --------------------------------------------------
# INVESTMENT RECOMMENDATIONS
# --------------------------------------------------

st.divider()

st.subheader("💡 Robo-Advisor Recommendations")

recommendations = {
    "Conservative": [
        "Prioritize capital preservation.",
        "Maintain a larger allocation to bonds and cash.",
        "Consider diversified, lower-volatility investments.",
        "Review your portfolio periodically."
    ],

    "Moderate": [
        "Balance growth and capital preservation.",
        "Maintain diversification across asset classes.",
        "Use equities for long-term growth.",
        "Rebalance periodically to maintain target allocations."
    ],

    "Aggressive": [
        "Prioritize long-term capital growth.",
        "Maintain greater exposure to equities.",
        "Be prepared for significant short-term volatility.",
        "Avoid making investment decisions based only on short-term market movements."
    ]
}

for recommendation in recommendations[risk_profile]:

    st.markdown(f"- {recommendation}")


# --------------------------------------------------
# DOWNLOADABLE PORTFOLIO REPORT
# --------------------------------------------------

st.divider()

st.subheader("📥 Download Investment Report")

report_df = allocation_df.copy()

report_df["Currency"] = currency
report_df["Risk Profile"] = risk_profile
report_df["Investment Horizon (Years)"] = investment_horizon
report_df["Expected Annual Return (%)"] = expected_return * 100
report_df["Estimated Portfolio Risk (%)"] = portfolio_risk * 100

csv_data = report_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Portfolio Allocation (CSV)",
    data=csv_data,
    file_name="investment_robo_advisor_report.csv",
    mime="text/csv"
)

projection_csv = projected_data.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Investment Projection (CSV)",
    data=projection_csv,
    file_name="investment_growth_projection.csv",
    mime="text/csv"
)


# --------------------------------------------------
# DISCLAIMER
# --------------------------------------------------

st.divider()

st.markdown("""
<div class="disclaimer">

<strong>Investment Disclaimer</strong>

This application is an educational robo-advisor prototype.
All expected returns, volatility figures, portfolio allocations,
and future investment projections are hypothetical assumptions.

Actual investment returns can differ substantially from these
estimates. Investments involve market risk, including the
potential loss of principal.

This application does not provide personalized financial,
tax, or legal advice and does not execute trades.

</div>
""", unsafe_allow_html=True)

st.caption(
    "Investment Robo Advisor | Built with Python and Streamlit"
)

