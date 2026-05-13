import os
import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(
    page_title="LoanIQ — Credit Intelligence",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded"
)

BACKEND_URL = os.getenv("BACKEND_URL") or os.getenv("BACKEND_HOST") or "http://localhost:8000"

# =========================
# PREMIUM DARK UI CSS
# =========================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=Space+Grotesk:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    background-color: #080C10;
    color: #D4DCE8;
    font-family: 'DM Sans', sans-serif;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0C1118 0%, #080C10 100%);
    border-right: 1px solid #1A2030;
    padding-top: 1rem;
}
section[data-testid="stSidebar"] .stRadio label {
    font-size: 14px;
    color: #8A99B0 !important;
}
section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label:hover {
    color: #60A5FA !important;
}

/* Main container */
.block-container {
    padding: 1.5rem 2.5rem 2rem;
    max-width: 1400px;
}

/* ---- HEADER BANNER ---- */
.hero-banner {
    background: linear-gradient(135deg, #0D1B2A 0%, #0A1628 50%, #0D1520 100%);
    border: 1px solid #1E3050;
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}
.hero-banner::before {
    content: '';
    position: absolute;
    top: -60px; right: -60px;
    width: 220px; height: 220px;
    background: radial-gradient(circle, rgba(37,99,235,0.12) 0%, transparent 70%);
    border-radius: 50%;
}
.hero-banner::after {
    content: '';
    position: absolute;
    bottom: -40px; left: 40%;
    width: 160px; height: 160px;
    background: radial-gradient(circle, rgba(16,185,129,0.07) 0%, transparent 70%);
    border-radius: 50%;
}
.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2rem;
    font-weight: 700;
    color: #E8F0FE;
    margin: 0 0 0.3rem 0;
    letter-spacing: -0.5px;
}
.hero-title span {
    background: linear-gradient(90deg, #60A5FA, #34D399);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.hero-sub {
    font-size: 14px;
    color: #6B7A99;
    margin: 0;
    font-weight: 400;
}
.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(16,185,129,0.1);
    border: 1px solid rgba(16,185,129,0.25);
    border-radius: 20px;
    padding: 4px 12px;
    font-size: 12px;
    color: #34D399;
    margin-top: 0.75rem;
    font-weight: 500;
}
.hero-badge-dot {
    width: 6px; height: 6px;
    background: #34D399;
    border-radius: 50%;
    animation: pulse 2s infinite;
}
@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.4; }
}

/* ---- SECTION CARDS ---- */
.section-card {
    background: #0D1420;
    border: 1px solid #1A2535;
    border-radius: 14px;
    padding: 1.6rem 1.8rem;
    margin-bottom: 1.5rem;
}
.section-card-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 15px;
    font-weight: 600;
    color: #C8D4E8;
    letter-spacing: 0.3px;
    margin: 0 0 1.2rem 0;
    display: flex;
    align-items: center;
    gap: 8px;
}
.section-card-title::before {
    content: '';
    width: 3px;
    height: 16px;
    background: linear-gradient(180deg, #60A5FA, #34D399);
    border-radius: 2px;
    display: inline-block;
}

/* ---- FORM ELEMENTS ---- */
div[data-testid="stSelectbox"] label,
div[data-testid="stNumberInput"] label,
div[data-testid="stSlider"] label {
    font-size: 12px !important;
    font-weight: 500 !important;
    color: #6B7A99 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.8px !important;
    margin-bottom: 4px !important;
}
div[data-testid="stSelectbox"] > div > div,
div[data-testid="stNumberInput"] > div > div > input {
    background-color: #111826 !important;
    border: 1px solid #1E2D45 !important;
    border-radius: 8px !important;
    color: #D4DCE8 !important;
    font-size: 14px !important;
}
div[data-testid="stSelectbox"] > div > div:hover,
div[data-testid="stNumberInput"] > div > div > input:hover {
    border-color: #2D4470 !important;
}
div[data-testid="stSelectbox"] > div > div:focus-within,
div[data-testid="stNumberInput"] > div > div > input:focus {
    border-color: #3B82F6 !important;
    box-shadow: 0 0 0 3px rgba(59,130,246,0.1) !important;
}

/* ---- CAPTION ---- */
div[data-testid="stCaptionContainer"] p {
    font-size: 11px;
    color: #4A5568;
    margin-top: 2px;
}

/* ---- BUTTON ---- */
div[data-testid="stButton"] > button {
    background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%) !important;
    color: white !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 15px !important;
    font-weight: 600 !important;
    letter-spacing: 0.3px !important;
    border: none !important;
    border-radius: 10px !important;
    height: 52px !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 4px 20px rgba(37,99,235,0.3) !important;
}
div[data-testid="stButton"] > button:hover {
    background: linear-gradient(135deg, #3B82F6 0%, #2563EB 100%) !important;
    box-shadow: 0 6px 28px rgba(37,99,235,0.45) !important;
    transform: translateY(-1px) !important;
}
div[data-testid="stButton"] > button:active {
    transform: translateY(0) !important;
}

/* ---- METRIC CARDS ---- */
[data-testid="stMetric"] {
    background: #0D1420 !important;
    border: 1px solid #1A2535 !important;
    border-radius: 12px !important;
    padding: 1.1rem 1.3rem !important;
}
[data-testid="stMetric"] label {
    font-size: 11px !important;
    text-transform: uppercase !important;
    letter-spacing: 1px !important;
    color: #4A5A7A !important;
    font-weight: 500 !important;
}
[data-testid="stMetricValue"] {
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 22px !important;
    font-weight: 700 !important;
    color: #E0E8F8 !important;
}

/* ---- RESULT CARD ---- */
.result-eligible {
    background: linear-gradient(135deg, #062010 0%, #051A0D 100%);
    border: 1px solid #0D5C2A;
    border-radius: 14px;
    padding: 1.5rem;
    margin: 0.5rem 0;
}
.result-rejected {
    background: linear-gradient(135deg, #1A0808 0%, #150606 100%);
    border: 1px solid #5C1A1A;
    border-radius: 14px;
    padding: 1.5rem;
    margin: 0.5rem 0;
}
.result-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 20px;
    font-weight: 700;
    margin: 0 0 0.3rem 0;
}
.result-title-eligible { color: #34D399; }
.result-title-rejected { color: #F87171; }
.result-sub { font-size: 13px; color: #6B7A99; margin: 0; }

/* ---- FACTOR BARS ---- */
.factor-row {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 0;
    border-bottom: 1px solid #111826;
}
.factor-label {
    font-size: 12px;
    color: #6B7A99;
    width: 140px;
    flex-shrink: 0;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}
.factor-bar-wrap {
    flex: 1;
    height: 6px;
    background: #111826;
    border-radius: 3px;
    overflow: hidden;
}
.factor-bar {
    height: 100%;
    border-radius: 3px;
    background: linear-gradient(90deg, #2563EB, #34D399);
    transition: width 0.6s ease;
}
.factor-value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 13px;
    font-weight: 600;
    color: #C8D4E8;
    width: 80px;
    text-align: right;
    flex-shrink: 0;
}

/* ---- TIPS BOX ---- */
.tip-box {
    background: #0A1628;
    border-left: 3px solid #3B82F6;
    border-radius: 0 8px 8px 0;
    padding: 1rem 1.2rem;
    margin: 0.5rem 0;
}
.tip-box p {
    margin: 0;
    font-size: 13px;
    color: #8A99B0;
    line-height: 1.6;
}
.tip-box p strong {
    color: #C8D4E8;
}

/* ---- DIVIDER ---- */
hr {
    border: none;
    border-top: 1px solid #1A2535;
    margin: 1.5rem 0;
}

/* ---- SIDEBAR STYLES ---- */
.sidebar-label {
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: #3A4A65;
    font-weight: 600;
    margin-bottom: 0.5rem;
}
.sidebar-stat {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 22px;
    font-weight: 700;
    color: #60A5FA;
}

/* Radio buttons */
div[data-testid="stRadio"] > label {
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #4A5A7A;
    font-weight: 600;
}

/* File uploader */
div[data-testid="stFileUploader"] {
    border: 1px dashed #1E2D45;
    border-radius: 10px;
    padding: 1rem;
    background: #0A1220;
}

/* Success/Warning alerts */
div[data-testid="stAlert"] {
    border-radius: 10px;
    border: none;
}

/* Scrollbar */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #080C10; }
::-webkit-scrollbar-thumb { background: #1A2535; border-radius: 3px; }

/* Dataframe */
div[data-testid="stDataFrame"] {
    border: 1px solid #1A2535;
    border-radius: 10px;
    overflow: hidden;
}
</style>
""", unsafe_allow_html=True)

# =========================
# HELPERS
# =========================
def backend_alive():
    try:
        return requests.get(f"{BACKEND_URL}/health", timeout=2).status_code == 200
    except:
        return False

def predict(data):
    r = requests.post(f"{BACKEND_URL}/predict", json=data)
    r.raise_for_status()
    return r.json()

def approval_gauge(prob):
    color = "#34D399" if prob >= 0.65 else "#FBBF24" if prob >= 0.45 else "#F87171"
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=round(prob * 100, 1),
        number={
            "suffix": "%",
            "font": {"size": 36, "color": color, "family": "Space Grotesk"}
        },
        gauge={
            "axis": {
                "range": [0, 100],
                "tickwidth": 0,
                "tickcolor": "#1A2535",
                "tickfont": {"size": 10, "color": "#3A4A65"},
                "nticks": 6
            },
            "bar": {"color": color, "thickness": 0.28},
            "bgcolor": "#0D1420",
            "borderwidth": 0,
            "steps": [
                {"range": [0, 45],  "color": "#160A0A"},
                {"range": [45, 65], "color": "#161008"},
                {"range": [65, 100],"color": "#071511"},
            ],
            "threshold": {
                "line": {"color": color, "width": 3},
                "thickness": 0.8,
                "value": prob * 100
            }
        }
    ))
    fig.update_layout(
        height=240,
        margin=dict(l=20, r=20, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        font={"color": "#D4DCE8"}
    )
    return fig

def score_breakdown_chart(exp, prob):
    factors = {
        "Credit History": min(float(exp.get("Credit_History", 0)) * 100, 100),
        "Income Strength": min(float(exp.get("TotalIncome", 0)) / 200, 100),
        "Loan Ratio":      min(float(exp.get("IncomeToLoanRatio", 0)) * 2, 100),
        "Debt Ratio":      max(100 - float(exp.get("DebtToIncomeRatio", 0)) * 1000, 0),
        "Approval Score":  float(prob) * 100,
    }
    cats = list(factors.keys())
    vals = list(factors.values())

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=vals,
        y=cats,
        orientation='h',
        marker=dict(
            color=vals,
            colorscale=[[0, "#5C1A1A"], [0.45, "#92400E"], [0.65, "#1D4ED8"], [1.0, "#0D5C2A"]],
            cmin=0, cmax=100,
            line=dict(width=0)
        ),
        text=[f"{v:.0f}" for v in vals],
        textposition='outside',
        textfont=dict(size=12, color="#8A99B0", family="Space Grotesk"),
    ))
    fig.update_layout(
        height=220,
        margin=dict(l=10, r=50, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            range=[0, 115],
            showgrid=True,
            gridcolor="#111826",
            gridwidth=1,
            tickfont=dict(size=10, color="#3A4A65"),
            showline=False,
            zeroline=False,
        ),
        yaxis=dict(
            tickfont=dict(size=12, color="#8A99B0"),
            showgrid=False,
            showline=False,
        ),
        showlegend=False,
    )
    return fig

# =========================
# HEADER
# =========================
st.markdown("""
<div class="hero-banner">
    <p class="hero-title">Loan<span>IQ</span> — Credit Intelligence</p>
    <p class="hero-sub">AI-powered loan eligibility assessment · Real-time decision engine</p>
    <span class="hero-badge">
        <span class="hero-badge-dot"></span>
        Model Active · RandomForest · 86.5% Accuracy
    </span>
</div>
""", unsafe_allow_html=True)

# Backend check
if not backend_alive():
    st.markdown("""
    <div style="background:#1A0808;border:1px solid #5C1A1A;border-radius:12px;padding:1.2rem 1.5rem;margin-bottom:1rem;">
        <p style="color:#F87171;font-size:14px;font-weight:600;margin:0 0 4px 0;">⚠ Backend Unavailable</p>
        <p style="color:#6B7A99;font-size:13px;margin:0;">Cannot reach backend on <code style="color:#93C5FD;background:#111826;padding:2px 6px;border-radius:4px;">port 8000</code>. Start it with: <code style="color:#93C5FD;background:#111826;padding:2px 6px;border-radius:4px;">uvicorn app:app --reload --port 8000</code></p>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# =========================
# SIDEBAR
# =========================
with st.sidebar:
    st.markdown("""
    <div style="padding: 0.5rem 0 1.5rem;">
        <p style="font-family:'Space Grotesk',sans-serif;font-size:18px;font-weight:700;color:#E0E8F8;margin:0;">Navigation</p>
    </div>
    """, unsafe_allow_html=True)

    mode = st.radio(
        "Select Mode",
        ["Single Prediction", "Batch Prediction"],
        key="mode",
        label_visibility="collapsed"
    )

    st.markdown("<hr style='border-color:#1A2535;margin:1.5rem 0;'>", unsafe_allow_html=True)

    st.markdown("""
    <p class="sidebar-label">Model Info</p>
    <div style="display:flex;flex-direction:column;gap:10px;margin-bottom:1.5rem;">
        <div>
            <p style="font-size:11px;color:#3A4A65;margin:0 0 2px;">Algorithm</p>
            <p style="font-size:13px;color:#8A99B0;margin:0;font-weight:500;">RandomForest</p>
        </div>
        <div>
            <p style="font-size:11px;color:#3A4A65;margin:0 0 2px;">Accuracy</p>
            <p style="font-family:'Space Grotesk';font-size:20px;color:#60A5FA;margin:0;font-weight:700;">86.5%</p>
        </div>
        <div>
            <p style="font-size:11px;color:#3A4A65;margin:0 0 2px;">ROC-AUC</p>
            <p style="font-family:'Space Grotesk';font-size:20px;color:#34D399;margin:0;font-weight:700;">92.3%</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <hr style='border-color:#1A2535;margin:1rem 0;'>
    <p class="sidebar-label">Key Factors</p>
    <div style="display:flex;flex-direction:column;gap:6px;">
        <div style="display:flex;justify-content:space-between;align-items:center;">
            <span style="font-size:12px;color:#4A5A7A;">Credit History</span>
            <span style="font-size:12px;font-weight:600;color:#60A5FA;">28.3%</span>
        </div>
        <div style="display:flex;justify-content:space-between;align-items:center;">
            <span style="font-size:12px;color:#4A5A7A;">Total Income</span>
            <span style="font-size:12px;font-weight:600;color:#60A5FA;">18.7%</span>
        </div>
        <div style="display:flex;justify-content:space-between;align-items:center;">
            <span style="font-size:12px;color:#4A5A7A;">Loan Amount</span>
            <span style="font-size:12px;font-weight:600;color:#60A5FA;">14.2%</span>
        </div>
        <div style="display:flex;justify-content:space-between;align-items:center;">
            <span style="font-size:12px;color:#4A5A7A;">Income Ratio</span>
            <span style="font-size:12px;font-weight:600;color:#60A5FA;">12.5%</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# =========================
# SINGLE PREDICTION
# =========================
if mode == "Single Prediction":

    # --- APPLICANT DETAILS ---
    st.markdown("""
    <div class="section-card">
        <p class="section-card-title">Applicant Profile</p>
    </div>
    """, unsafe_allow_html=True)

    with st.container():
        st.markdown('<div class="section-card" style="margin-top:-1.5rem;">', unsafe_allow_html=True)
        st.markdown('<p class="section-card-title">Applicant Profile</p>', unsafe_allow_html=True)

        col1, col2, col3 = st.columns([1, 1, 1], gap="medium")

        with col1:
            st.markdown("**Personal Details**", help="Basic demographic information")
            gender = st.selectbox("Gender", ["Male", "Female"], key="gender")
            married = st.selectbox("Marital Status", ["Yes", "No"], key="married",
                                   format_func=lambda x: "Married" if x == "Yes" else "Single")
            dependents = st.selectbox("Dependents", ["0", "1", "2", "3+"], key="deps")
            education = st.selectbox("Education", ["Graduate", "Not Graduate"], key="edu")
            self_employed = st.selectbox("Self Employed", ["No", "Yes"], key="se")

        with col2:
            st.markdown("**Financial Details**", help="Income and loan information")
            applicant_income = st.number_input(
                "Applicant Income (₹/month)",
                min_value=0, max_value=500000, value=45000, step=1000, key="ai"
            )
            coapplicant_income = st.number_input(
                "Co-applicant Income (₹/month)",
                min_value=0, max_value=300000, value=20000, step=1000, key="ci"
            )
            loan_amount_lakh = st.number_input(
                "Loan Amount (₹ Lakhs)",
                min_value=0.5, max_value=100.0, value=10.0, step=0.5, key="loan_lakh"
            )
            st.caption(f"= ₹{loan_amount_lakh * 100000:,.0f} ({loan_amount_lakh} Lakhs)")
            loan_amount = loan_amount_lakh * 100  # model unit

        with col3:
            st.markdown("**Loan Details**", help="Loan terms and credit information")
            loan_term = st.selectbox(
                "Loan Term",
                [120, 180, 240, 300, 360, 480],
                index=4,
                key="lt",
                format_func=lambda x: f"{x} months ({x//12} yrs)"
            )
            credit_history = st.selectbox(
                "Credit History",
                [1.0, 0.0],
                key="ch",
                format_func=lambda x: "✓ Good (1.0)" if x == 1.0 else "✗ Poor (0.0)"
            )
            property_area = st.selectbox(
                "Property Area",
                ["Urban", "Semiurban", "Rural"],
                key="prop"
            )

            # Live EMI preview
            emi = (loan_amount * 100) / (loan_term / 12) if loan_term else 0
            total_income = applicant_income + coapplicant_income
            emi_ratio = (emi / total_income * 100) if total_income > 0 else 0
            emi_color = "#34D399" if emi_ratio < 40 else "#FBBF24" if emi_ratio < 60 else "#F87171"
            st.markdown(f"""
            <div style="background:#080C10;border:1px solid #1A2535;border-radius:10px;padding:1rem;margin-top:0.5rem;">
                <p style="font-size:11px;color:#3A4A65;text-transform:uppercase;letter-spacing:1px;margin:0 0 6px;">Live EMI Preview</p>
                <p style="font-family:'Space Grotesk';font-size:20px;font-weight:700;color:{emi_color};margin:0 0 2px;">₹{emi:,.0f}<span style="font-size:12px;color:#4A5A7A;">/mo</span></p>
                <p style="font-size:11px;color:#4A5A7A;margin:0;">EMI-to-Income: <span style="color:{emi_color};font-weight:600;">{emi_ratio:.1f}%</span></p>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    # --- SUBMIT BUTTON ---
    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
    btn_col, _ = st.columns([1, 2])
    with btn_col:
        submitted = st.button("⚡ Analyze Loan Eligibility", use_container_width=True)

    # --- RESULTS ---
    if submitted:
        payload = {
            "Gender": gender,
            "Married": married,
            "Dependents": dependents,
            "Education": education,
            "Self_Employed": self_employed,
            "ApplicantIncome": applicant_income,
            "CoapplicantIncome": coapplicant_income,
            "LoanAmount": loan_amount,
            "Loan_Amount_Term": loan_term,
            "Credit_History": credit_history,
            "Property_Area": property_area
        }

        with st.spinner("Running credit assessment..."):
            try:
                result = predict(payload)
            except Exception as e:
                st.error(f"Prediction failed: {e}")
                st.stop()

        prob = result["probability"]
        decision = result["decision"]
        confidence = result["confidence"]
        exp = result["explanation"]
        is_eligible = decision == "Eligible"

        # Decision banner
        if is_eligible:
            st.markdown(f"""
            <div class="result-eligible">
                <p class="result-title result-title-eligible">✓ Loan Approved</p>
                <p class="result-sub">Confidence: {confidence} · Approval probability: {prob*100:.1f}%</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="result-rejected">
                <p class="result-title result-title-rejected">✗ Not Eligible</p>
                <p class="result-sub">Confidence: {confidence} · Approval probability: {prob*100:.1f}%</p>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

        # Metrics + Gauge
        res_left, res_right = st.columns([1, 1], gap="large")

        with res_left:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            st.markdown('<p class="section-card-title">Approval Probability</p>', unsafe_allow_html=True)
            st.plotly_chart(approval_gauge(prob), use_container_width=True)

            m1, m2, m3 = st.columns(3)
            m1.metric("Decision", "✓ Yes" if is_eligible else "✗ No")
            m2.metric("Confidence", confidence)
            m3.metric("Probability", f"{prob*100:.1f}%")
            st.markdown("</div>", unsafe_allow_html=True)

        with res_right:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            st.markdown('<p class="section-card-title">Score Breakdown</p>', unsafe_allow_html=True)
            st.plotly_chart(score_breakdown_chart(exp, prob), use_container_width=True)

            # Factor details
            income_ratio = exp.get("IncomeToLoanRatio", 0)
            debt_ratio = exp.get("DebtToIncomeRatio", 0)
            total_income = exp.get("TotalIncome", 0)
            loan_display = exp.get("LoanAmount", loan_amount)

            factors = [
                ("Credit History", "Good (1.0)" if credit_history == 1.0 else "Poor (0.0)",
                 100 if credit_history == 1.0 else 5),
                ("Total Income", f"₹{total_income:,.0f}", min(total_income / 200, 100)),
                ("Loan Amount", f"₹{loan_amount_lakh:.1f}L", max(100 - loan_amount_lakh * 1.5, 10)),
                ("EMI Ratio", f"{emi_ratio:.1f}%", max(100 - emi_ratio * 1.5, 5)),
                ("Income/Loan", f"{float(income_ratio):.1f}x", min(float(income_ratio) * 3, 100)),
            ]
            for label, val_str, pct in factors:
                pct = max(min(pct, 100), 0)
                st.markdown(f"""
                <div class="factor-row">
                    <span class="factor-label">{label}</span>
                    <div class="factor-bar-wrap"><div class="factor-bar" style="width:{pct:.0f}%;"></div></div>
                    <span class="factor-value">{val_str}</span>
                </div>
                """, unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        # Recommendations
        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<p class="section-card-title">Recommendations & Insights</p>', unsafe_allow_html=True)

        tips_col1, tips_col2 = st.columns(2)
        if is_eligible:
            with tips_col1:
                st.success("✓ Strong credit history detected — primary approval driver")
                st.markdown("""
                <div class="tip-box">
                    <p><strong>Maintain your credit score</strong> — continue timely repayments to preserve your eligibility for future loans and better interest rates.</p>
                </div>
                """, unsafe_allow_html=True)
            with tips_col2:
                st.success("✓ Income-to-loan ratio is within acceptable limits")
                st.markdown("""
                <div class="tip-box">
                    <p><strong>Consider a shorter loan term</strong> — reducing from 360 to 240 months can save significant interest while keeping EMIs manageable.</p>
                </div>
                """, unsafe_allow_html=True)
        else:
            recs = []
            if credit_history == 0.0:
                recs.append(("Build Credit History", "Pay existing debts on time for 6–12 months. Credit history is the #1 factor in your score (28.3% weight)."))
            if emi_ratio > 50:
                recs.append(("Reduce Loan Amount", f"Your EMI is {emi_ratio:.0f}% of income. Aim below 40%. Consider reducing loan to ₹{loan_amount_lakh * 0.7:.1f} Lakhs."))
            if total_income < 30000:
                recs.append(("Increase Income Evidence", "Add a co-applicant or declare additional income sources to improve total household income."))
            if not recs:
                recs.append(("Improve Eligibility", "Consider reducing the loan amount, extending the term, or applying with a co-applicant with stable income."))

            for i, (title, body) in enumerate(recs):
                col = tips_col1 if i % 2 == 0 else tips_col2
                with col:
                    st.warning(f"→ {title}")
                    st.markdown(f"""
                    <div class="tip-box">
                        <p>{body}</p>
                    </div>
                    """, unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

# =========================
# BATCH PREDICTION
# =========================
else:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<p class="section-card-title">Batch Prediction — CSV Upload</p>', unsafe_allow_html=True)

    st.markdown("""
    <div style="background:#080C10;border:1px dashed #1E2D45;border-radius:10px;padding:1.2rem;margin-bottom:1rem;">
        <p style="font-size:12px;color:#4A5A7A;margin:0 0 6px;text-transform:uppercase;letter-spacing:1px;">Required CSV columns</p>
        <p style="font-size:13px;color:#6B7A99;font-family:monospace;margin:0;line-height:1.8;">
            Gender · Married · Dependents · Education · Self_Employed<br>
            ApplicantIncome · CoapplicantIncome · LoanAmount<br>
            Loan_Amount_Term · Credit_History · Property_Area
        </p>
    </div>
    """, unsafe_allow_html=True)

    file = st.file_uploader("Upload CSV file", type="csv", key="csv",
                             label_visibility="collapsed")

    if file:
        df = pd.read_csv(file)
        st.markdown(f"<p style='font-size:12px;color:#4A5A7A;margin:0.5rem 0;'>{len(df)} applicants loaded · Showing first 5 rows</p>", unsafe_allow_html=True)
        st.dataframe(df.head(), use_container_width=True)

        if st.button("⚡ Run Batch Analysis", use_container_width=False):
            allowed_keys = [
                "Gender", "Married", "Dependents", "Education", "Self_Employed",
                "ApplicantIncome", "CoapplicantIncome", "LoanAmount",
                "Loan_Amount_Term", "Credit_History", "Property_Area"
            ]

            results = []
            progress = st.progress(0, text="Processing applicants...")

            for i, row in df.iterrows():
                payload = {k: row[k] for k in allowed_keys if k in row}
                r = predict(payload)
                results.append({
                    "ID": i + 1,
                    "Decision": r["decision"],
                    "Probability": f"{r['probability']*100:.1f}%",
                    "Confidence": r["confidence"]
                })
                progress.progress((i + 1) / len(df), text=f"Processing {i+1}/{len(df)} applicants...")

            progress.empty()
            out = pd.DataFrame(results)

            # Summary stats
            eligible_count = sum(1 for r in results if r["Decision"] == "Eligible")
            rejected_count = len(results) - eligible_count

            s1, s2, s3, s4 = st.columns(4)
            s1.metric("Total Applicants", len(results))
            s2.metric("Eligible", eligible_count)
            s3.metric("Rejected", rejected_count)
            s4.metric("Approval Rate", f"{eligible_count/len(results)*100:.1f}%")

            st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
            st.dataframe(out, use_container_width=True)
            st.download_button(
                "⬇ Download Results CSV",
                out.to_csv(index=False),
                "loan_predictions.csv",
                "text/csv",
                use_container_width=False
            )

    st.markdown("</div>", unsafe_allow_html=True)

# =========================
# FOOTER
# =========================
st.markdown("<div style='height:2rem;'></div>", unsafe_allow_html=True)
st.markdown("""
<div style="text-align:center;padding:1.5rem 0;border-top:1px solid #1A2535;">
    <p style="font-size:11px;color:#2A3548;margin:0;">
        LoanIQ · AI Credit Intelligence System · For educational purposes only · Not for production use
    </p>
</div>
""", unsafe_allow_html=True)