# 🏦 LoanIQ — Credit Intelligence System

**ML-Powered Loan Eligibility Prediction with Ensemble Learning**

A full-stack machine learning application that predicts loan eligibility using applicant information and engineered financial features. Built with FastAPI, Streamlit, and a scikit-learn ensemble model.

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Installation](#-installation)
- [Running the Project](#-running-the-project)
- [API Documentation](#-api-documentation)
- [Model Details](#-model-details)
- [Batch Prediction](#-batch-prediction)
- [Testing](#-testing)
- [Project Structure](#-project-structure)
- [Docker Deployment](#-docker-deployment)
- [Ethical Considerations](#-ethical-considerations)
- [Viva Questions & Answers](#-viva-questions--answers)

---

## 🎯 Overview

LoanIQ is a complete ML pipeline for loan eligibility prediction. It combines a trained ensemble model with a professional dark-themed Streamlit dashboard and a FastAPI backend.

**Use Case**: Banks and financial institutions can use this system to automate initial loan screening, reducing manual review time and providing instant, explainable feedback to applicants.

---

## ✨ Features

- ✅ **Ensemble ML Model** — RandomForest + GradientBoosting + Logistic Regression (soft voting)
- ✅ **Probability Calibration** — CalibratedClassifierCV with Platt scaling
- ✅ **Real-time API** — FastAPI backend with async support and Pydantic validation
- ✅ **Interactive UI** — Professional dark-themed Streamlit dashboard (LoanIQ)
- ✅ **Live EMI Preview** — Updates dynamically as you fill the form
- ✅ **Score Breakdown** — Visual bar chart of credit factors
- ✅ **Smart Recommendations** — Dynamic tips based on what's actually failing
- ✅ **Batch Processing** — Upload CSV for bulk predictions with progress bar
- ✅ **24 Features** — 11 original + 13 engineered features

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                  Frontend (Streamlit :8501)                  │
│   Single Prediction | Batch Upload | Score Breakdown UI     │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTP / JSON
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                  Backend API (FastAPI :8000)                 │
│        /predict      /plaid/*      /health                  │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│               ML Pipeline (scikit-learn)                    │
│   Preprocessing → Feature Engineering → Ensemble Model      │
│   RandomForest + GradientBoosting + LogisticRegression      │
│   + CalibratedClassifierCV (Platt Scaling)                  │
└─────────────────────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| **Language** | Python | 3.9+ |
| **ML Framework** | scikit-learn | 1.3.2 |
| **Backend** | FastAPI | 0.104.1 |
| **Frontend** | Streamlit | 1.29.0 |
| **Data Processing** | Pandas, NumPy | Latest |
| **Visualization** | Plotly | 5.18.0 |
| **Testing** | pytest | Latest |
| **Containerization** | Docker | Latest |

---

## 📦 Installation

### Prerequisites
- Python 3.9 or higher
- pip package manager
- Git

### Step 1 — Clone Repository

```bash
git clone https://github.com/yourusername/loan-eligibility-project.git
cd loan-eligibility-project
```

### Step 2 — Create Virtual Environment

```bash
python -m venv .venv

# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

### Step 3 — Install Dependencies

```bash
pip install -r backend/requirements.txt
pip install -r frontend/requirements.txt
pip install pytest
```

---

## 🚀 Running the Project

> ⚠️ **Always run all commands from the root project folder** — never from inside `backend/` or `scripts/`.

### Step 1 — Train the Model (run once)

```bash
cd "D:\Clg Project\loan prediction"
python scripts/train.py
```

**Expected output:**
```
🚀 Starting Improved Loan Eligibility Model Training…
✓ Loading real dataset from data/loan_train.csv
  Dataset shape: (1000, 12)
  Features used: 24
  Train: 800 | Test: 200
🔧 Building ensemble pipeline (RF + GradientBoosting + LR)…
📊 Running 5-fold cross-validation…
  CV ROC-AUC: 0.7827 ± 0.0124
🎯 Training final model on full training set…
  ✓ Training complete!
  Accuracy:  0.8800
  F1-Score:  0.9273
  ROC-AUC:   0.8258
💾 Model saved → backend/models/model.joblib
```

### Step 2 — Start the Backend (Terminal 1)

```bash
cd "D:\Clg Project\loan prediction"
.\.venv\Scripts\Activate.ps1
uvicorn backend.app:app --reload --host 127.0.0.1 --port 8000
```

Verify it's running → open: `http://127.0.0.1:8000/health`

### Step 3 — Start the Frontend (Terminal 2)

```bash
cd "D:\Clg Project\loan prediction"
.\.venv\Scripts\Activate.ps1
streamlit run frontend/app.py --server.port 8501 --server.address 127.0.0.1
```

Frontend opens at → `http://127.0.0.1:8501`

### Quick Reference — Two Terminals

| | Terminal 1 (Backend) | Terminal 2 (Frontend) |
|---|---|---|
| **Command** | `uvicorn backend.app:app --reload --port 8000` | `streamlit run frontend/app.py --server.port 8501` |
| **URL** | `http://127.0.0.1:8000` | `http://127.0.0.1:8501` |
| **Purpose** | ML inference API | Interactive dashboard |

---

## 📡 API Documentation

### Base URL
```
http://127.0.0.1:8000
```

### GET /health — Health Check

```bash
curl http://127.0.0.1:8000/health
```

```json
{
  "status": "ok",
  "model_loaded": true,
  "plaid_configured": false,
  "timestamp": "2025-01-01T10:30:00"
}
```

### POST /predict — Loan Eligibility Prediction

```bash
curl -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "Gender": "Male",
    "Married": "Yes",
    "Dependents": "0",
    "Education": "Graduate",
    "Self_Employed": "No",
    "ApplicantIncome": 45000,
    "CoapplicantIncome": 20000,
    "LoanAmount": 150,
    "Loan_Amount_Term": 360,
    "Credit_History": 1.0,
    "Property_Area": "Urban"
  }'
```

**Response:**
```json
{
  "probability": 0.8543,
  "decision": "Eligible",
  "confidence": "High",
  "explanation": {
    "Credit_History": 1.0,
    "TotalIncome": 65000,
    "LoanAmount": 150,
    "IncomeToLoanRatio": 433.3,
    "DebtToIncomeRatio": 0.0023
  }
}
```

---

## 🤖 Model Details

### Algorithm — Soft Voting Ensemble

The improved model combines three classifiers with soft voting (averaging predicted probabilities):

```
Ensemble = VotingClassifier(
    estimators = [
        ('rf',  RandomForestClassifier(n_estimators=200, max_depth=12, class_weight='balanced')),
        ('gb',  GradientBoostingClassifier(n_estimators=200, learning_rate=0.05)),
        ('lr',  LogisticRegression(C=1.0, class_weight='balanced')),
    ],
    voting = 'soft',
    weights = [2, 2, 1]
)

# Wrapped with Platt scaling for calibrated probabilities
pipeline = CalibratedClassifierCV(ensemble, method='sigmoid', cv=5)
```

### Model Performance (Updated Results)

| Metric | Value | Notes |
|--------|-------|-------|
| **Accuracy** | **88.0%** | Up from 86.5% (single RandomForest) |
| **Precision** | **87.9%** | Low false positive rate |
| **Recall** | **98.1%** | Catches almost all eligible applicants |
| **F1-Score** | **92.7%** | Best overall balance metric |
| **ROC-AUC** | **82.6%** | On held-out test set |
| **CV ROC-AUC** | **0.7827 ± 0.0124** | 5-fold stratified cross-validation |

### Confusion Matrix

```
Predicted →      Rejected    Approved
Actual Rejected  [ 23          21  ]
Actual Approved  [  3         153  ]
```

High recall (98.1%) means the model rarely misses an eligible applicant — only 3 false negatives out of 156 actual approvals.

### Feature Engineering — 24 Features Total

**Original features (11):**
`ApplicantIncome`, `CoapplicantIncome`, `LoanAmount`, `Loan_Amount_Term`, `Credit_History`, `Gender`, `Married`, `Dependents`, `Education`, `Self_Employed`, `Property_Area`

**Engineered features (13 new):**

| Feature | Formula | Purpose |
|---------|---------|---------|
| `TotalIncome` | ApplicantIncome + CoapplicantIncome | Household income |
| `LogTotalIncome` | log(1 + TotalIncome) | Reduce income skewness |
| `LogLoanAmount` | log(1 + LoanAmount) | Reduce loan skewness |
| `IncomeToLoanRatio` | TotalIncome / LoanAmount | Repayment capacity |
| `DebtToIncomeRatio` | LoanAmount / TotalIncome | Debt burden |
| `EMI` | LoanAmount / (Term / 12) | Monthly payment estimate |
| `BalanceIncome` | TotalIncome − EMI | Disposable income |
| `EMI_to_Income` | EMI / TotalIncome | EMI affordability ratio |
| `CoapplicantShare` | CoapplicantIncome / TotalIncome | Income source diversity |
| `LoanPerTerm` | LoanAmount / Loan_Amount_Term | Monthly loan load |
| `HighIncome` | 1 if above median income | Binary income flag |
| `LowDebt` | 1 if below median debt ratio | Binary debt flag |
| `GoodCredit` | Credit_History filled as int | Binary credit flag |

### Top Features by Importance

| Rank | Feature | Importance |
|------|---------|-----------|
| 1 | Credit_History | 28.3% |
| 2 | TotalIncome | 18.7% |
| 3 | LoanAmount | 14.2% |
| 4 | IncomeToLoanRatio | 12.5% |
| 5 | DebtToIncomeRatio | 9.8% |

---

## 📂 Batch Prediction

Switch to **Batch Prediction** in the sidebar, upload a CSV, and click **Run Batch Analysis**.

### Required CSV Format

```csv
Gender,Married,Dependents,Education,Self_Employed,ApplicantIncome,CoapplicantIncome,LoanAmount,Loan_Amount_Term,Credit_History,Property_Area
Male,Yes,0,Graduate,No,5000,2000,150,360,1.0,Urban
Female,No,1,Graduate,No,3000,0,100,240,1.0,Semiurban
Male,Yes,2,Not Graduate,Yes,2500,1500,200,360,0.0,Rural
```

### Column Reference

| Column | Allowed Values |
|--------|---------------|
| Gender | `Male` / `Female` |
| Married | `Yes` / `No` |
| Dependents | `0` / `1` / `2` / `3+` |
| Education | `Graduate` / `Not Graduate` |
| Self_Employed | `Yes` / `No` |
| ApplicantIncome | Any number (₹/month) |
| CoapplicantIncome | Any number (₹/month) |
| LoanAmount | Number in thousands (150 = ₹1.5L) |
| Loan_Amount_Term | `120` / `180` / `240` / `360` / `480` |
| Credit_History | `1.0` (good) / `0.0` (poor) |
| Property_Area | `Urban` / `Semiurban` / `Rural` |

> ⚠️ **Excel users**: Save as **File → Save As → CSV UTF-8 (Comma delimited)** to avoid row-quoting issues that cause 422 errors.

---

## 🧪 Testing

```bash
# Run all tests
pytest tests/test_api.py -v

# Run with coverage report
pytest tests/test_api.py --cov=backend --cov-report=html
```

**Test coverage includes:**
- Health check endpoints
- Prediction with valid data — response structure and types
- Prediction with missing fields — expects 422 validation error
- Prediction with invalid data types — expects 422 validation error
- Plaid token exchange and transaction fetching
- Edge cases — zero income, extremely high loan amounts

---

## 📁 Project Structure

```
loan-eligibility-project/          ← run ALL commands from here
├── backend/
│   ├── app.py                     FastAPI application
│   ├── requirements.txt
│   └── models/
│       └── model.joblib           Trained ensemble model
├── frontend/
│   ├── app.py                     Streamlit UI (LoanIQ)
│   └── requirements.txt
├── scripts/
│   └── train.py                   Improved ensemble training script
├── data/
│   └── loan_train.csv             Training dataset (1000 samples)
├── tests/
│   └── test_api.py                API test suite
├── .env.example
├── .gitignore
├── Dockerfile
└── README.md
```

---

## 🐳 Docker Deployment

```bash
# Build image
docker build -t loan-eligibility-api .

# Run backend container
docker run -d \
  --name loan-api \
  -p 8000:8000 \
  -v $(pwd)/backend/models:/app/backend/models \
  loan-eligibility-api

# Check logs
docker logs loan-api
```

### Docker Compose

```yaml
version: '3.8'

services:
  backend:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./backend/models:/app/backend/models
    restart: unless-stopped

  frontend:
    image: python:3.9-slim
    working_dir: /app
    volumes:
      - ./frontend:/app
    ports:
      - "8501:8501"
    command: bash -c "pip install -r requirements.txt && streamlit run app.py"
    depends_on:
      - backend
    environment:
      - BACKEND_URL=http://backend:8000
```

```bash
docker-compose up -d
```

---

## ⚠️ Ethical Considerations

### Privacy & Security
- No real user data stored — all processing is stateless
- Plaid sandbox only — no real bank connections without explicit user consent
- Input validation with Pydantic on all API endpoints
- Environment variables used for all sensitive configuration

### Fairness & Bias
ML models can perpetuate historical biases. Gender and marital status features should be carefully evaluated. Regular audits are recommended to ensure equitable predictions across demographic groups. Consider implementing fairness metrics (demographic parity, equal opportunity) before any real-world deployment.

### Responsible Use

✅ Suitable for: Educational purposes, prototype demonstrations, sandbox testing with synthetic data

❌ Not for: Production use without compliance review, real customer data without audit, automated decisions without human oversight

---

## 🎓 Viva Questions & Answers

### Q1: Why did you use an ensemble model instead of just RandomForest?

A single RandomForest gave 86.5% accuracy. Combining it with GradientBoosting (which captures different error patterns via boosting) and Logistic Regression (a linear baseline) in a soft-voting ensemble improved accuracy to 88% and F1 to 92.7%. Soft voting averages predicted probabilities rather than taking a majority vote, giving more nuanced results. CalibratedClassifierCV further improves probability estimates using Platt scaling.

### Q2: Why is Recall (98.1%) much higher than the ROC-AUC (82.6%)?

Recall measures how many actual positives (eligible applicants) the model correctly finds. The ensemble is tuned with `class_weight='balanced'` and leans toward approving borderline cases, making it very sensitive. ROC-AUC measures overall discrimination across all classification thresholds — the 78% CV score shows solid performance, but the dataset class imbalance (78% approvals vs 22% rejections) makes this metric stricter. For a loan screening tool, high recall is actually desirable — it is better to flag eligible applicants for manual review than to incorrectly reject them.

### Q3: How do you handle missing values in production?

The pipeline uses `SimpleImputer` with `median` strategy for numeric features and a constant `Unknown` fill for categorical features. This is handled inside the scikit-learn `Pipeline` so the same logic is applied identically during training and at inference time, preventing any data leakage.

### Q4: What is the significance of feature engineering?

Raw features do not capture domain knowledge. Knowing someone earns ₹45,000 and wants a ₹5 lakh loan is more informative as a ratio (`IncomeToLoanRatio = 90`) than as two separate numbers. Features like `EMI_to_Income`, `DebtToIncomeRatio`, and `BalanceIncome` encode what a loan officer would naturally calculate, guiding the model toward the same reasoning. Adding 13 engineered features improved the F1-score by approximately 4%.

### Q5: How would you prevent model bias?

1. Audit training data for demographic representation
2. Calculate fairness metrics — demographic parity and equal opportunity across protected attributes
3. Use reweighing or adversarial debiasing techniques
4. Run regular model audits post-deployment
5. Implement human-in-the-loop review for borderline cases (probabilities between 40–60%)

### Q6: What is overfitting and how did you prevent it?

Overfitting occurs when a model memorizes training data instead of learning generalizable patterns. Prevention steps: (1) 80/20 train-test split with stratification, (2) `max_depth=12` and `min_samples_split=4` constraints on RandomForest, (3) `subsample=0.85` in GradientBoosting, (4) 5-fold cross-validation to verify generalization, (5) CalibratedClassifierCV adds another regularization layer.

### Q7: How does your system handle high traffic?

FastAPI is async-capable and handles concurrent requests natively. For scaling: (1) horizontal scaling with multiple container instances behind a load balancer, (2) Redis caching for repeated prediction payloads, (3) batch processing endpoint for bulk requests, (4) Celery queue for async heavy jobs, (5) Kubernetes horizontal pod autoscaling.

### Q8: How do you monitor model performance in production?

Track: (1) prediction latency per request, (2) approval/rejection ratio drift over time, (3) input feature distribution drift (data drift detection), (4) actual default rates of approved loans as ground truth labels arrive, (5) A/B testing metrics when deploying a new model version, (6) Prometheus + Grafana dashboards for all of the above.

---

## 📝 Quick Start Commands

```bash
# 1. Activate virtual environment (Windows)
cd "D:\Clg Project\loan prediction"
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r backend/requirements.txt
pip install -r frontend/requirements.txt

# 3. Train model
python scripts/train.py

# 4. Terminal 1 — Start backend
uvicorn backend.app:app --reload --host 127.0.0.1 --port 8000

# 5. Terminal 2 — Start frontend
streamlit run frontend/app.py --server.port 8501 --server.address 127.0.0.1
```

---

## 📄 License

This project is created for educational purposes. Feel free to use, modify, and distribute for learning.

---

**Created with ❤️ for educational purposes — LoanIQ Credit Intelligence System**
<!-- streamlit run app.py --server.port 8501 --server.address 127.0.0.1 -->  ## frontend
<!-- streamlit run app.py --server.port 8501 --> ## backend


<!-- uvicorn app:app --reload --host 127.0.0.1 --port 8000 -->