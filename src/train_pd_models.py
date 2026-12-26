from pathlib import Path
import warnings

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, log_loss
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from lightgbm import LGBMClassifier
from xgboost import XGBClassifier


DATA_PATH = Path("data/processed/crest_modeling_dataset.csv")
MODEL_DIR = Path("models/pd_models")
METRICS_PATH = MODEL_DIR / "initial_model_comparison.csv"

RANDOM_STATE = 42

# Candidate predictors approved in the feature policy.
# application_type is excluded because it has only one value
# in the training cohort.

NUMERIC_FEATURES = [
    "loan_amnt",
    "funded_amnt",
    "int_rate",
    "installment",
    "annual_inc",
    "dti",
    "delinq_2yrs",
    "fico_range_low",
    "fico_range_high",
    "inq_last_6mths",
    "open_acc",
    "pub_rec",
    "revol_bal",
    "revol_util",
    "total_acc",
    "dti_is_999",
    "dti_is_negative_sentinel",
]

CATEGORICAL_FEATURES = [
    "term",
    "grade",
    "emp_length",
    "home_ownership",
    "verification_status",
    "purpose",
]

MODEL_A_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES

MODEL_B_FEATURES = [
    col for col in MODEL_A_FEATURES
    if col not in ["grade", "int_rate"]
]

USE_COLUMNS = list(dict.fromkeys(
    ["default", "evaluation_split"] + MODEL_A_FEATURES
))


def load_train_validation_data():
    print("Loading training and validation records...")

    chunks = []

    for chunk in pd.read_csv(
        DATA_PATH,
        usecols=USE_COLUMNS,
        chunksize=100_000,
    ):
        selected = chunk[
            chunk["evaluation_split"].isin(["train", "validation"])
        ].copy()

        if not selected.empty:
            chunks.append(selected)

    data = pd.concat(chunks, ignore_index=True)

    train = data[data["evaluation_split"] == "train"].copy()
    validation = data[
        data["evaluation_split"] == "validation"
    ].copy()

    return train, validation


def build_preprocessor(features, scale_numeric=False):
    numeric = [
        col for col in NUMERIC_FEATURES if col in features
    ]

    categorical = [
        col for col in CATEGORICAL_FEATURES if col in features
    ]

    numeric_steps = [
        ("imputer", SimpleImputer(strategy="median"))
    ]

    if scale_numeric:
        numeric_steps.append(
            ("scaler", StandardScaler())
        )

    numeric_pipeline = Pipeline(numeric_steps)

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore")),
    ])

    return ColumnTransformer([
        ("numeric", numeric_pipeline, numeric),
        ("categorical", categorical_pipeline, categorical),
    ])


def get_models():
    return {
        "Logistic Regression": LogisticRegression(
            max_iter=2000,
            solver="lbfgs",
            random_state=RANDOM_STATE,
        ),

        "LightGBM": LGBMClassifier(
            objective="binary",
            n_estimators=300,
            learning_rate=0.05,
            num_leaves=31,
            subsample=0.8,
            subsample_freq=1,
            colsample_bytree=0.8,
            reg_lambda=1.0,
            random_state=RANDOM_STATE,
            n_jobs=-1,
            verbosity=-1,
        ),

        "XGBoost": XGBClassifier(
            objective="binary:logistic",
            n_estimators=300,
            max_depth=4,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8,
            reg_lambda=1.0,
            eval_metric="logloss",
            tree_method="hist",
            random_state=RANDOM_STATE,
            n_jobs=-1,
        ),
    }


def main():
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Processed dataset not found: {DATA_PATH}"
        )

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    train, validation = load_train_validation_data()

    y_train = train["default"].astype(int)
    y_validation = validation["default"].astype(int)

    print("\nDATA SUMMARY")
    print("=" * 60)
    print(f"Training rows:   {len(train):,}")
    print(f"Validation rows: {len(validation):,}")
    print(f"Training defaults: {y_train.sum():,}")
    print(f"Validation defaults: {y_validation.sum():,}")

    feature_sets = {
        "Model A": MODEL_A_FEATURES,
        "Model B": MODEL_B_FEATURES,
    }

    results = []

    for feature_set_name, features in feature_sets.items():
        print("\n" + "=" * 60)
        print(feature_set_name)
        print(f"Number of predictors: {len(features)}")
        print("=" * 60)

        X_train = train[features]
        X_validation = validation[features]

        for model_name, estimator in get_models().items():
            print(f"\nTraining {model_name}...")

            scale_numeric = model_name == "Logistic Regression"

            preprocessor = build_preprocessor(
                features,
                scale_numeric=scale_numeric,
            )

            pipeline = Pipeline([
                ("preprocessor", preprocessor),
                ("model", estimator),
            ])

            with warnings.catch_warnings():
                warnings.simplefilter("default")
                pipeline.fit(X_train, y_train)

            train_probabilities = pipeline.predict_proba(
                X_train
            )[:, 1]

            validation_probabilities = pipeline.predict_proba(
                X_validation
            )[:, 1]

            train_auc = roc_auc_score(
                y_train, train_probabilities
            )

            validation_auc = roc_auc_score(
                y_validation, validation_probabilities
            )

            train_logloss = log_loss(
                y_train, train_probabilities
            )

            validation_logloss = log_loss(
                y_validation, validation_probabilities
            )

            print(f"Training ROC-AUC:   {train_auc:.4f}")
            print(f"Validation ROC-AUC: {validation_auc:.4f}")
            print(f"Training Log Loss:  {train_logloss:.4f}")
            print(f"Validation Log Loss:{validation_logloss:.4f}")

            results.append({
                "feature_set": feature_set_name,
                "model": model_name,
                "train_roc_auc": train_auc,
                "validation_roc_auc": validation_auc,
                "train_log_loss": train_logloss,
                "validation_log_loss": validation_logloss,
                "train_validation_auc_gap": train_auc - validation_auc,
                "predictor_count": len(features),
            })

            model_filename = (
                f"{feature_set_name.lower().replace(' ', '_')}_"
                f"{model_name.lower().replace(' ', '_')}.joblib"
            )

            joblib.dump(
                pipeline,
                MODEL_DIR / model_filename,
            )

            print(f"Saved: {model_filename}")

    results_df = pd.DataFrame(results)

    results_df = results_df.sort_values(
        "validation_roc_auc",
        ascending=False,
    )

    results_df.to_csv(METRICS_PATH, index=False)

    print("\n" + "=" * 75)
    print("INITIAL MODEL COMPARISON")
    print("=" * 75)

    print(
        results_df[
            [
                "feature_set",
                "model",
                "train_roc_auc",
                "validation_roc_auc",
                "train_log_loss",
                "validation_log_loss",
                "train_validation_auc_gap",
            ]
        ].to_string(index=False)
    )

    print(f"\nMetrics saved to: {METRICS_PATH}")
    print(f"Model artifacts saved in: {MODEL_DIR}")

    print("\nInitial model training completed.")
    print("The test cohort has not been used.")


if __name__ == "__main__":
    main()
