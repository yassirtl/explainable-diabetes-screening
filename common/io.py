"""Loading the handover files from Member 2 (outputs/model) in one consistent way."""
from pathlib import Path

import pandas as pd
import xgboost as xgb

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "diabetes_dataset.csv"
MODEL_DIR = ROOT / "outputs" / "model"
DICTIONARY = ROOT / "data_dictionary.csv"


def load_handover(model_dir=MODEL_DIR, data=DATA):
    """Returns dict with model, features, X_test (index=ID, model column order),
    predictions (index=ID) and threshold."""
    model_dir = Path(model_dir)
    features = (model_dir / "features.txt").read_text().split()
    model = xgb.XGBClassifier()
    model.load_model(model_dir / "model.json")
    df = pd.read_csv(data)
    test = df[df["split"] == "test"].set_index("ID")
    preds = pd.read_csv(model_dir / "predictions.csv").set_index("ID")
    X_test = test.loc[preds.index, features]          # same patients, same order as predictions
    threshold = float((model_dir / "threshold.txt").read_text())
    return {"model": model, "features": features, "X_test": X_test,
            "predictions": preds, "threshold": threshold}


def load_dictionary(path=DICTIONARY):
    return pd.read_csv(path).set_index("variable")
