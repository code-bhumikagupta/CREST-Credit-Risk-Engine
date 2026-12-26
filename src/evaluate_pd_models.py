from pathlib import Path

import joblib
import pandas as pd

from sklearn.metrics import (
    roc_auc_score,
    average_precision_score,
    log_loss,
    brier_score_loss,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)
from sklearn.calibration import calibration_curve

from train_pd_models import (
    MODEL_DIR,
    load_train_validation_data,
    MODEL_A_FEATURES,
    MODEL_B_FEATURES,
)


OUTPUT_DIR = Path("models/pd_models/evaluation")
THRESHOLDS = [0.20, 0.30, 0.40, 0.50, 0.60]


def evaluate_model(
    feature_set,
    model_name,
    features,
    validation,
    y_true,
):
    filename = (
        f"{feature_set.lower().replace(' ', '_')}_"
        f"{model_name.lower().replace(' ', '_')}.joblib"
    )

    model_path = MODEL_DIR / filename

    if not model_path.exists():
        raise FileNotFoundError(
            f"Model artifact not found: {model_path}"
        )

    pipeline = joblib.load(model_path)

    X_validation = validation[features]

    probabilities = pipeline.predict_proba(X_validation)[:, 1]

    predictions_050 = (probabilities >= 0.50).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y_true,
        predictions_050,
        labels=[0, 1],
    ).ravel()

    metrics = {
        "feature_set": feature_set,
        "model": model_name,
        "roc_auc": roc_auc_score(y_true, probabilities),
        "pr_auc": average_precision_score(y_true, probabilities),
        "log_loss": log_loss(y_true, probabilities),
        "brier_score": brier_score_loss(y_true, probabilities),
        "accuracy_at_050": accuracy_score(
            y_true, predictions_050
        ),
        "precision_at_050": precision_score(
            y_true, predictions_050, zero_division=0
        ),
        "recall_at_050": recall_score(
            y_true, predictions_050, zero_division=0
        ),
        "f1_at_050": f1_score(
            y_true, predictions_050, zero_division=0
        ),
        "true_negatives": tn,
        "false_positives": fp,
        "false_negatives": fn,
        "true_positives": tp,
    }

    threshold_results = []

    for threshold in THRESHOLDS:
        predictions = (probabilities >= threshold).astype(int)

        tn, fp, fn, tp = confusion_matrix(
            y_true,
            predictions,
            labels=[0, 1],
        ).ravel()

        threshold_results.append({
            "feature_set": feature_set,
            "model": model_name,
            "threshold": threshold,
            "accuracy": accuracy_score(y_true, predictions),
            "precision": precision_score(
                y_true, predictions, zero_division=0
            ),
            "recall": recall_score(
                y_true, predictions, zero_division=0
            ),
            "f1": f1_score(
                y_true, predictions, zero_division=0
            ),
            "true_negatives": tn,
            "false_positives": fp,
            "false_negatives": fn,
            "true_positives": tp,
        })

    fraction_of_positives, mean_predicted_value = calibration_curve(
        y_true,
        probabilities,
        n_bins=10,
        strategy="quantile",
    )

    calibration_results = []

    for bin_number, (observed, predicted) in enumerate(
        zip(fraction_of_positives, mean_predicted_value),
        start=1,
    ):
        calibration_results.append({
            "feature_set": feature_set,
            "model": model_name,
            "bin": bin_number,
            "mean_predicted_probability": predicted,
            "observed_default_fraction": observed,
        })

    print(
        f"{feature_set} | {model_name}: "
        f"ROC-AUC={metrics['roc_auc']:.4f}, "
        f"PR-AUC={metrics['pr_auc']:.4f}, "
        f"Brier={metrics['brier_score']:.4f}"
    )

    return metrics, threshold_results, calibration_results


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading validation data...")
    _, validation = load_train_validation_data()

    y_true = validation["default"].astype(int)

    print("\nVALIDATION DATA")
    print("=" * 65)
    print(f"Rows: {len(validation):,}")
    print(f"Defaults: {y_true.sum():,}")
    print(f"Default fraction: {y_true.mean():.4%}")

    model_definitions = [
        ("Model A", "Logistic Regression", MODEL_A_FEATURES),
        ("Model A", "LightGBM", MODEL_A_FEATURES),
        ("Model A", "XGBoost", MODEL_A_FEATURES),
        ("Model B", "Logistic Regression", MODEL_B_FEATURES),
        ("Model B", "LightGBM", MODEL_B_FEATURES),
        ("Model B", "XGBoost", MODEL_B_FEATURES),
    ]

    all_metrics = []
    all_thresholds = []
    all_calibration = []

    print("\nEVALUATING SIX SAVED MODELS")
    print("=" * 65)

    for feature_set, model_name, features in model_definitions:
        metrics, thresholds, calibration = evaluate_model(
            feature_set,
            model_name,
            features,
            validation,
            y_true,
        )

        all_metrics.append(metrics)
        all_thresholds.extend(thresholds)
        all_calibration.extend(calibration)

    metrics_df = pd.DataFrame(all_metrics).sort_values(
        "roc_auc",
        ascending=False,
    )

    thresholds_df = pd.DataFrame(all_thresholds)
    calibration_df = pd.DataFrame(all_calibration)

    metrics_df.to_csv(
        OUTPUT_DIR / "validation_metrics.csv",
        index=False,
    )

    thresholds_df.to_csv(
        OUTPUT_DIR / "threshold_comparison.csv",
        index=False,
    )

    calibration_df.to_csv(
        OUTPUT_DIR / "calibration_curves.csv",
        index=False,
    )

    print("\nVALIDATION MODEL COMPARISON")
    print("=" * 100)
    print(metrics_df.to_string(index=False))

    print("\nTHRESHOLD COMPARISON")
    print("=" * 100)
    print(
        thresholds_df[
            [
                "feature_set",
                "model",
                "threshold",
                "precision",
                "recall",
                "f1",
                "false_positives",
                "false_negatives",
            ]
        ].to_string(index=False)
    )

    print("\nEvaluation files saved in:")
    print(OUTPUT_DIR)


if __name__ == "__main__":
    main()
