import pandas as pd
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, accuracy_score
import joblib
import os

def train_trust_model():
    """
    Trains a Trust & Reputation model for AgroIdentity.

    Features aligned with AgroIdentityV2 smart-contract trust score:
      - txn_rate     : Transaction success rate (0.0-1.0)
      - repayment    : Binary repayment history (0 or 1)
      - dao_activity : DAO/community participation count (0-50)
      - farm_size    : Hectares (0.5-10)
      - tenure       : Years active (1-15)

    Label derivation mirrors the on-chain getTrustScore() formula:
      score = txn_rate*0.40 + repayment*0.30 + (dao_activity/50)*0.15
              + min(tenure/10,1)*0.10 + min(farm_size/5,1)*0.05
      label = 1 if score > 0.60 else 0
    """
    print("=" * 60)
    print("AgroAgent Trust Model Training")
    print("=" * 60)

    n_samples = 8000
    rng = np.random.default_rng(42)

    # ---- Generate realistic Ugandan smallholder behavioral data ----
    txn_rate = rng.beta(5, 2, n_samples)           # skew toward high success
    txn_rate = np.clip(txn_rate, 0.3, 1.0)

    repayment = rng.choice([0, 1], n_samples, p=[0.15, 0.85])

    dao_activity = rng.exponential(8, n_samples).astype(int)
    dao_activity = np.clip(dao_activity, 0, 50)

    farm_size = rng.lognormal(0.5, 0.7, n_samples)
    farm_size = np.clip(farm_size, 0.3, 15.0).round(1)

    tenure = rng.integers(1, 16, n_samples)

    # ---- Composite trust score (mirrors on-chain logic) ----
    score = (
        txn_rate * 0.40
        + repayment * 0.30
        + np.minimum(dao_activity / 50, 1.0) * 0.15
        + np.minimum(tenure / 10, 1.0) * 0.10
        + np.minimum(farm_size / 5, 1.0) * 0.05
    )

    # Inject noise so the model learns non-trivial boundaries
    noise = rng.normal(0, 0.04, n_samples)
    noisy_score = score + noise
    labels = (noisy_score > 0.60).astype(int)

    df = pd.DataFrame({
        'txn_rate': txn_rate,
        'repayment': repayment,
        'dao_activity': dao_activity,
        'farm_size': farm_size,
        'tenure': tenure,
        'label': labels
    })

    print(f"Samples: {n_samples}  |  Trusted: {labels.sum()}  |  High Risk: {n_samples - labels.sum()}")
    print(f"Class balance: {labels.mean():.1%} trusted\n")

    X = df.drop('label', axis=1)
    y = df['label']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    print("Training GradientBoostingClassifier...")
    model = GradientBoostingClassifier(
        n_estimators=200,
        learning_rate=0.08,
        max_depth=4,
        min_samples_leaf=20,
        subsample=0.8,
        random_state=42
    )
    model.fit(X_train, y_train)

    # ---- Evaluate ----
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"\nTest accuracy: {acc:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=["High Risk", "Trusted"]))

    cv = cross_val_score(model, X, y, cv=5, scoring='accuracy')
    print(f"5-fold CV accuracy: {cv.mean():.4f} (+/- {cv.std():.4f})")

    # ---- Feature importance ----
    importances = dict(zip(X.columns, model.feature_importances_))
    print("\nFeature importance:")
    for feat, imp in sorted(importances.items(), key=lambda x: -x[1]):
        print(f"  {feat:15s}: {imp:.4f}")

    # ---- Save ----
    model_dir = os.path.join(os.path.dirname(__file__), '..', 'models')
    os.makedirs(model_dir, exist_ok=True)
    model_path = os.path.join(model_dir, 'trust_score_model.joblib')
    joblib.dump(model, model_path)
    print(f"\nModel saved to {model_path}")
    print("=" * 60)

if __name__ == "__main__":
    train_trust_model()
