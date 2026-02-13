"""
JAK2 gene score predictor.

Loads model, QuantileTransformer, and preprocess params (median values).
Input: DataFrame with lab/clinical features.
Output: DataFrame with JAK2_score column.
"""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import load


class JAK2Predictor:
    """
    JAK2 gene score predictor.
    Missing values are filled with median from healthy samples (saved in preprocess params).
    """

    def __init__(self, model_dir: str = None):
        """
        Load model, QuantileTransformer, and preprocess params from model_dir.

        Parameters
        ----------
        model_dir : str, optional
            Directory containing artifacts. Default: same directory as this module / artifacts
        """
        if model_dir is None:
            model_dir = str(Path(__file__).parent / "artifacts")
        self.model_dir = Path(model_dir)
        if not self.model_dir.exists():
            raise FileNotFoundError(f"Model directory not found: {self.model_dir}")

        self.model = load(self.model_dir / "JAK2_model.joblib")
        self.qt = load(self.model_dir / "JAK2_quantile_transformer.joblib")
        with open(self.model_dir / "JAK2_preprocess_params.json", "r", encoding="utf-8") as f:
            params = json.load(f)
        self.median_values = params["median_values"]
        self.feature_cols = params["feature_cols"]
        self.features_for_qt = params["features_for_qt"]
        self.input_features = params["INPUT_FEATURES"]

    def _resolve_columns(self, df: pd.DataFrame, column_mapping: dict = None) -> pd.DataFrame:
        """
        Map input columns to standard feature names.
        Returns DataFrame with standard column names; missing columns get median-filled values.
        """
        resolved = {}
        for std_name in self.input_features:
            if std_name in df.columns:
                resolved[std_name] = df[std_name].copy()
            elif column_mapping and std_name in column_mapping:
                for alias in column_mapping[std_name]:
                    if alias in df.columns:
                        resolved[std_name] = df[alias].copy()
                        break
                else:
                    resolved[std_name] = pd.Series(
                        [self.median_values[std_name]] * len(df),
                        index=df.index,
                    )
            else:
                resolved[std_name] = pd.Series(
                    [self.median_values[std_name]] * len(df),
                    index=df.index,
                )
        return pd.DataFrame(resolved, index=df.index)

    def predict(
        self,
        df: pd.DataFrame,
        id_col: str = "pid",
        column_mapping: dict = None,
    ) -> pd.DataFrame:
        """
        Predict JAK2 scores for each row.

        Parameters
        ----------
        df : DataFrame
            Input with lab/clinical features. Column names should match INPUT_FEATURES
            or column_mapping aliases.
        id_col : str
            ID column name (preserved in output).
        column_mapping : dict, optional
            Maps standard feature name -> list of aliases for column matching.

        Returns
        -------
        DataFrame
            Original df with JAK2_score column added.
        """
        out = df.copy()

        # Resolve columns (map aliases, fill missing with median)
        X_df = self._resolve_columns(df, column_mapping)

        # Fill NaN with median (缺失值用健康人 median)
        for col in X_df.columns:
            if col in self.median_values and X_df[col].isna().any():
                X_df[col] = X_df[col].fillna(self.median_values[col])

        # age: if values look like 0-100 integers, divide by 100
        if "age" in X_df.columns:
            ages = X_df["age"].values
            if np.issubdtype(ages.dtype, np.integer) and ages.max() > 1:
                X_df["age"] = X_df["age"] / 100.0

        # Any remaining NaN: fill with median (no fillna(0))
        for col in self.feature_cols:
            if col in X_df.columns and X_df[col].isna().any():
                X_df[col] = X_df[col].fillna(self.median_values.get(col, 0.0))

        # Ensure feature order matches training
        X = X_df[self.feature_cols].values

        # Percentile transform (only features that were in qt fit)
        features_qt = [c for c in self.features_for_qt if c in self.feature_cols]
        X_qt = X_df[features_qt].values
        X_transformed = self.qt.transform(X_qt)

        # Build full feature matrix: transformed features + age (if not in qt)
        X_final = np.zeros((len(X), len(self.feature_cols)))
        for i, col in enumerate(self.feature_cols):
            if col in features_qt:
                idx_qt = features_qt.index(col)
                X_final[:, i] = X_transformed[:, idx_qt]
            else:
                X_final[:, i] = X[:, i]

        scores = self.model.predict_proba(X_final)[:, 1]
        out["JAK2_score"] = scores
        return out
