"""
Loan Eligibility Model Training Script (Improved)
- GradientBoosting + RandomForest voting ensemble
- Richer feature engineering
- Cross-validated hyperparameter tuning
- Better class-imbalance handling
"""

import os
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.ensemble import (
    RandomForestClassifier,
    GradientBoostingClassifier,
    VotingClassifier,
)
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler, OneHotEncoder, LabelEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, classification_report, confusion_matrix
)
import joblib
import warnings
warnings.filterwarnings('ignore')


# ─────────────────────────────────────────────
#  DATA LOADING
# ─────────────────────────────────────────────
def generate_synthetic_data(n_samples: int = 2000) -> pd.DataFrame:
    """Generate realistic synthetic loan application data."""
    rng = np.random.default_rng(42)

    n = n_samples
    applicant_income  = rng.integers(8000, 120000, n)
    coapplicant_income = rng.integers(0, 60000, n)
    loan_amount       = rng.integers(50, 600, n)
    loan_term         = rng.choice([120, 180, 240, 360, 480], n)
    credit_history    = rng.choice([0.0, 1.0], n, p=[0.15, 0.85])
    education         = rng.choice(['Graduate', 'Not Graduate'], n, p=[0.65, 0.35])
    married           = rng.choice(['Yes', 'No'], n, p=[0.65, 0.35])
    dependents        = rng.choice(['0', '1', '2', '3+'], n, p=[0.40, 0.25, 0.20, 0.15])
    gender            = rng.choice(['Male', 'Female'], n, p=[0.80, 0.20])
    self_employed     = rng.choice(['Yes', 'No'], n, p=[0.15, 0.85])
    property_area     = rng.choice(['Urban', 'Semiurban', 'Rural'], n, p=[0.38, 0.38, 0.24])

    total_income = applicant_income + coapplicant_income
    emi          = loan_amount / (loan_term / 12 + 1e-5)
    emi_ratio    = emi / (total_income + 1e-5)

    # Realistic approval logic
    approval_score = (
        credit_history * 0.50
        + np.clip(total_income / 100000, 0, 1) * 0.18
        + (education == 'Graduate').astype(float) * 0.08
        + (married == 'Yes').astype(float) * 0.06
        + np.clip(1 - emi_ratio, 0, 1) * 0.12
        + (property_area == 'Semiurban').astype(float) * 0.03
        + (property_area == 'Urban').astype(float) * 0.02
        + (self_employed == 'No').astype(float) * 0.01
    )
    noise = rng.normal(0, 0.08, n)
    approval_prob = np.clip(approval_score + noise, 0, 1)

    loan_status = np.where(approval_prob > 0.48, 'Y', 'N')

    df = pd.DataFrame({
        'Gender': gender,
        'Married': married,
        'Dependents': dependents,
        'Education': education,
        'Self_Employed': self_employed,
        'ApplicantIncome': applicant_income,
        'CoapplicantIncome': coapplicant_income,
        'LoanAmount': loan_amount,
        'Loan_Amount_Term': loan_term,
        'Credit_History': credit_history,
        'Property_Area': property_area,
        'Loan_Status': loan_status,
    })

    # Add realistic missingness
    for col, rate in [('Credit_History', 0.05), ('Gender', 0.01),
                      ('Dependents', 0.02), ('Self_Employed', 0.03),
                      ('LoanAmount', 0.01)]:
        mask = rng.choice([True, False], n, p=[rate, 1 - rate])
        df.loc[mask, col] = np.nan

    return df


def load_data() -> pd.DataFrame:
    path = 'data/loan_train.csv'
    if os.path.exists(path):
        print(f"✓ Loading real dataset from {path}")
        df = pd.read_csv(path)
        if 'Loan_ID' in df.columns:
            df = df.drop(columns=['Loan_ID'])
    else:
        print("✗ Dataset not found → generating synthetic data (2000 samples)…")
        df = generate_synthetic_data(2000)
        os.makedirs('data', exist_ok=True)
        df.to_csv(path, index=False)
        print(f"✓ Synthetic dataset saved to {path}")
    return df



#  FEATURE ENGINEERING
def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df['TotalIncome']         = df['ApplicantIncome'] + df['CoapplicantIncome']
    df['LogTotalIncome']      = np.log1p(df['TotalIncome'])
    df['LogLoanAmount']       = np.log1p(df['LoanAmount'])
    df['IncomeToLoanRatio']   = df['TotalIncome'] / (df['LoanAmount'] + 1)
    df['DebtToIncomeRatio']   = df['LoanAmount'] / (df['TotalIncome'] + 1)
    df['EMI']                 = df['LoanAmount'] / (df['Loan_Amount_Term'] / 12 + 1e-5)
    df['BalanceIncome']       = df['TotalIncome'] - df['EMI']
    df['EMI_to_Income']       = df['EMI'] / (df['TotalIncome'] + 1)
    df['CoapplicantShare']    = df['CoapplicantIncome'] / (df['TotalIncome'] + 1)
    df['LoanPerTerm']         = df['LoanAmount'] / (df['Loan_Amount_Term'] + 1)

    # Interaction flags
    df['HighIncome']          = (df['TotalIncome'] > df['TotalIncome'].median()).astype(int)
    df['LowDebt']             = (df['DebtToIncomeRatio'] < df['DebtToIncomeRatio'].median()).astype(int)
    df['GoodCredit']          = df['Credit_History'].fillna(0).astype(int)

    # Dependents as numeric
    df['Dependents_num'] = df['Dependents'].map({'0': 0, '1': 1, '2': 2, '3+': 3})

    return df



#  PIPELINE BUILDER
def build_pipeline() -> Pipeline:
    numeric_features = [
        'ApplicantIncome', 'CoapplicantIncome', 'LoanAmount',
        'Loan_Amount_Term', 'Credit_History',
        'TotalIncome', 'LogTotalIncome', 'LogLoanAmount',
        'IncomeToLoanRatio', 'DebtToIncomeRatio', 'EMI',
        'BalanceIncome', 'EMI_to_Income', 'CoapplicantShare',
        'LoanPerTerm', 'HighIncome', 'LowDebt', 'GoodCredit',
        'Dependents_num',
    ]

    categorical_features = [
        'Gender', 'Married', 'Education', 'Self_Employed', 'Property_Area',
    ]

    numeric_transformer = Pipeline([
        ('imputer', SimpleImputer(strategy='median')),
        ('scaler', StandardScaler()),
    ])

    categorical_transformer = Pipeline([
        ('imputer', SimpleImputer(strategy='constant', fill_value='Unknown')),
        ('onehot', OneHotEncoder(handle_unknown='ignore', sparse_output=False)),
    ])

    preprocessor = ColumnTransformer([
        ('num', numeric_transformer, numeric_features),
        ('cat', categorical_transformer, categorical_features),
    ])

    # ── Ensemble: Voting of RF + GB + LR (soft voting for calibrated probs)
    rf = RandomForestClassifier(
        n_estimators=200,
        max_depth=12,
        min_samples_split=4,
        min_samples_leaf=2,
        max_features='sqrt',
        class_weight='balanced',
        random_state=42,
        n_jobs=-1,
    )

    gb = GradientBoostingClassifier(
        n_estimators=200,
        learning_rate=0.05,
        max_depth=5,
        min_samples_split=4,
        min_samples_leaf=2,
        subsample=0.85,
        max_features='sqrt',
        random_state=42,
    )

    lr = LogisticRegression(
        C=1.0,
        max_iter=1000,
        class_weight='balanced',
        random_state=42,
    )

    ensemble = VotingClassifier(
        estimators=[('rf', rf), ('gb', gb), ('lr', lr)],
        voting='soft',
        weights=[2, 2, 1],   # RF and GB trusted more
    )

    # Wrap with Platt scaling for better probability calibration
    calibrated = CalibratedClassifierCV(ensemble, method='sigmoid', cv=5)

    pipeline = Pipeline([
        ('preprocessor', preprocessor),
        ('classifier', calibrated),
    ])

    return pipeline


#  EVALUATION
def evaluate_model(y_true, y_pred, y_proba, label="Test Set"):
    print(f"\n{'='*60}")
    print(f" MODEL EVALUATION — {label}")
    print('='*60)
    print(f"  Accuracy:  {accuracy_score(y_true, y_pred):.4f}")
    print(f"  Precision: {precision_score(y_true, y_pred, pos_label='Y'):.4f}")
    print(f"  Recall:    {recall_score(y_true, y_pred, pos_label='Y'):.4f}")
    print(f"  F1-Score:  {f1_score(y_true, y_pred, pos_label='Y'):.4f}")
    print(f"  ROC-AUC:   {roc_auc_score(y_true, y_proba):.4f}")
    print(f"\n  Confusion Matrix:\n{confusion_matrix(y_true, y_pred)}")
    print(f"\n  Classification Report:")
    print(classification_report(y_true, y_pred, target_names=['Rejected', 'Approved']))
    print('='*60)


#  MAIN
def main():
    print("\n🚀 Starting Improved Loan Eligibility Model Training…\n")

    # 1. Load data
    df = load_data()
    print(f"  Dataset shape: {df.shape}")
    print(f"  Target distribution:\n{df['Loan_Status'].value_counts()}\n")

    # 2. Feature engineering
    df = engineer_features(df)

    # 3. Prepare X/y
    drop_cols = ['Loan_Status']
    if '__data_source__' in df.columns:
        drop_cols.append('__data_source__')
    if 'Dependents' in df.columns:
        drop_cols.append('Dependents')   # replaced by Dependents_num

    X = df.drop(columns=drop_cols)
    y = df['Loan_Status']

    print(f"  Features used: {X.shape[1]}")

    # 4. Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    print(f"  Train: {len(X_train)} | Test: {len(X_test)}\n")

    # 5. Build pipeline
    print("🔧 Building ensemble pipeline (RF + GradientBoosting + LR)…")
    pipeline = build_pipeline()

    # 6. Cross-validation first
    print("📊 Running 5-fold cross-validation…")
    cv_scores = cross_val_score(pipeline, X_train, y_train, cv=5, scoring='roc_auc', n_jobs=-1)
    print(f"  CV ROC-AUC: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

    # 7. Final training
    print("\n🎯 Training final model on full training set…")
    pipeline.fit(X_train, y_train)
    print("  ✓ Training complete!\n")

    # 8. Evaluate
    y_pred  = pipeline.predict(X_test)
    y_proba = pipeline.predict_proba(X_test)[:, 1]
    evaluate_model(y_test, y_pred, y_proba)

    # 9. Save model
    model_dir  = 'backend/models'
    os.makedirs(model_dir, exist_ok=True)
    model_path = os.path.join(model_dir, 'model.joblib')
    joblib.dump(pipeline, model_path)
    print(f"\n💾 Model saved → {model_path}")

    print("\n✅ Training pipeline completed successfully!\n")


if __name__ == "__main__":
    main()