"""
Train JAK2 gene model and export artifacts for inference.

Exports:
- JAK2_model.joblib
- JAK2_quantile_transformer.joblib
- JAK2_preprocess_params.json (median values, feature order for inference)
"""
import json
import os
import warnings

import numpy as np
import pandas as pd
import xgboost as xgb
from joblib import dump
from sklearn.preprocessing import QuantileTransformer

warnings.filterwarnings("ignore")

# ================================================================
# CONFIG
# ================================================================
_PROJECT_ROOT = os.environ.get(
    "PHENO2GENE_PROJECT_ROOT",
    os.path.expanduser("~/project/pheno2gene"),
)
PERCENTILE_DATA_PATH = os.environ.get(
    "JAK2_PERCENTILE_DATA_PATH",
    os.path.join(
        _PROJECT_ROOT,
        "code/0130-cluster-train-test/001-cluster-train-test-percentile90/percentile_transformed_data.csv",
    ),
)
GENE_PARQUET_PATH = os.environ.get(
    "JAK2_GENE_PARQUET_PATH",
    os.path.join(_PROJECT_ROOT, "data/20260116/最终位点基因V7.parquet"),
)
# Override with env JAK2_REFERENCE_DATA_PATH if reference is elsewhere
REFERENCE_DATA_PATH = os.environ.get(
    "JAK2_REFERENCE_DATA_PATH",
    "/home/wuw/liusa/20260201_1 高原全部人群+JAK2相关疾病+温附一温附二其他疾病+体检健康人+胃肠道出血(basic,lab,sign)(加上5种诊断标签和体检健康人标签).parquet",
)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ARTIFACTS_DIR = os.path.join(SCRIPT_DIR, "artifacts")

INPUT_FEATURES = [
    "lab_float_UA_UCR", "lab_float_UA_UK", "lab_float_UA_UNa",
    "lab_float_Chem_ALB", "lab_float_Chem_ALP", "lab_float_Chem_ALT",
    "lab_float_ApoA", "lab_float_ApoB", "lab_float_Chem_AST",
    "lab_float_Chem_DBIL", "lab_float_Chem_UREA", "lab_float_Chem_Ca",
    "lab_float_Chem_TC", "lab_float_Chem_CREA", "lab_float_Chem_CRP",
    "lab_float_Chem_GGT", "lab_float_Chem_FBG", "lab_float_Chem_HbA1c",
    "lab_float_Chem_HDL_C", "lab_float_IGF-1", "lab_float_Chem_LDL_C",
    "lab_float_Chem_P", "lab_float_Endo_SHBG", "lab_float_Chem_TBIL",
    "lab_float_Endo_T", "lab_float_Chem_TP", "lab_float_Chem_TG",
    "lab_float_Chem_UA", "lab_float_Cystatin_C", "lab_float_Lipoprotein A",
    "lab_float_Vitamin_D", "lab_float_CBC_WBC", "lab_float_CBC_RBC",
    "lab_float_CBC_Hb", "lab_float_CBC_Hct", "lab_float_CBC_MCV",
    "lab_float_CBC_MCH", "lab_float_CBC_MCHC", "lab_float_CBC_RDW",
    "lab_float_CBC_PLT", "lab_float_CBC_PCT", "lab_float_CBC_MPV",
    "lab_float_CBC_PDW", "lab_float_Lymphocyte_count",
    "lab_float_Monocyte_count", "lab_float_Neutrophill_count",
    "lab_float_Eosinophill_count", "lab_float_Basophill_count",
    "lab_float_CBC_LYMPH_perc", "lab_float_CBC_MONO_perc",
    "lab_float_CBC_NEUT_perc", "lab_float_CBC_EOS_perc",
    "lab_float_CBC_BASO_perc", "lab_float_CBC_RET_perc",
    "lab_float_Reticulocyte_count", "lab_float_Mean_reticulocyte_volume",
    "lab_float_Mean_sphered_cell_volume",
    "lab_float_Immature_reticulocyte_fraction",
    "lab_float_High_light scatter_reticulocyte percentage",
    "lab_float_High_light scatter_reticulocyte_count",
    "sign_bmi", "age",
]

XGB_N_ESTIMATORS = 300
XGB_MAX_DEPTH = 6
XGB_LEARNING_RATE = 0.05
XGB_SUBSAMPLE = 0.8
XGB_COLSAMPLE_BYTREE = 0.8
XGB_MIN_CHILD_WEIGHT = 3
XGB_GAMMA = 0.1
XGB_REG_ALPHA = 0.1
XGB_REG_LAMBDA = 1.0
MIN_POSITIVE_SAMPLES = 100
MIN_NEGATIVE_SAMPLES = 100
RANDOM_STATE = 42
GENE_NAME = "JAK2"
# Healthy samples with feature missing rate > this are excluded from median/qt computation
HEALTHY_MISSING_RATE_THRESHOLD = 0.7

os.makedirs(ARTIFACTS_DIR, exist_ok=True)


def get_genes_with_enriched_clusters(gene_cluster_stats_path):
    """Get listA genes (genes with significantly enriched clusters)."""
    gene_stats_df = pd.read_csv(gene_cluster_stats_path)
    cluster_cols = [c for c in gene_stats_df.columns if c.startswith("cluster_")]
    cluster_ids = sorted(
        set(int(c.split("_")[1]) for c in cluster_cols if "size" in c)
    )
    enriched_genes_list = []
    for _, gene_row in gene_stats_df.iterrows():
        gene_name = gene_row["gene"]
        has_enriched = False
        for cid in cluster_ids:
            fold_col = f"cluster_{cid}_fold_enrichment"
            pval_col = f"cluster_{cid}_fisher_pvalue"
            if fold_col in gene_row.index and pval_col in gene_row.index:
                fold = gene_row[fold_col]
                pval = gene_row[pval_col]
                if (
                    not pd.isna(pval)
                    and pval < 0.05
                    and not pd.isna(fold)
                    and fold > 1.0
                ):
                    has_enriched = True
                    break
        if has_enriched:
            enriched_genes_list.append(gene_name)
    return enriched_genes_list


def load_percentile_data_all(data_path):
    """Load all percentile data. Returns df_all, feature_cols."""
    df = pd.read_csv(data_path)
    feature_cols = [col for col in INPUT_FEATURES if col in df.columns]
    return df, feature_cols


def load_JAK2_labels(gene_path, df_all):
    """
    Load JAK2 labels from gene parquet.
    Supports both listA flow (JAK2_hom, JAK2_het, JAK2_hom_ref) and direct column check.
    Returns df_with_genes, gene_aa_col (JAK2_AAaa).
    """
    try:
        import polars as pl
        gene_df = pl.read_parquet(gene_path).to_pandas()
    except Exception:
        gene_df = pd.read_parquet(gene_path)

    hom_col = f"{GENE_NAME}_hom"
    het_col = f"{GENE_NAME}_het"
    ref_col = f"{GENE_NAME}_hom_ref"
    aa_col = f"{GENE_NAME}_AAaa"

    if hom_col not in gene_df.columns or het_col not in gene_df.columns or ref_col not in gene_df.columns:
        raise ValueError(
            f"Gene parquet must contain {hom_col}, {het_col}, {ref_col}. "
            f"Found columns: {list(gene_df.columns)[:20]}..."
        )

    gene_df = gene_df[["eid", hom_col, het_col, ref_col]].copy()
    gene_df["eid"] = gene_df["eid"].astype(str)
    gene_df[hom_col] = gene_df[hom_col].fillna(0).astype(np.int8)
    gene_df[het_col] = gene_df[het_col].fillna(0).astype(np.int8)
    gene_df[ref_col] = gene_df[ref_col].fillna(0).astype(np.int8)
    gene_df[aa_col] = np.select(
        [
            (gene_df[hom_col] == 1) | (gene_df[het_col] == 1),
            gene_df[ref_col] == 1,
        ],
        [1, 0],
        default=2,
    ).astype(np.int8)

    pos = (gene_df[aa_col] == 1).sum()
    neg_c = (gene_df[aa_col] == 0).sum()
    if pos < MIN_POSITIVE_SAMPLES or neg_c < MIN_NEGATIVE_SAMPLES:
        raise ValueError(
            f"JAK2: need >= {MIN_POSITIVE_SAMPLES} positive and >= {MIN_NEGATIVE_SAMPLES} negative. "
            f"Got pos={pos}, neg={neg_c}"
        )

    df_all = df_all.copy()
    df_all["pid"] = df_all["pid"].astype(str)
    df_with_genes = df_all.merge(
        gene_df[["eid", aa_col]], left_on="pid", right_on="eid", how="inner"
    )
    df_with_genes = df_with_genes.drop(columns=["eid"])
    return df_with_genes, aa_col


def load_reference_healthy(reference_path):
    """Load healthy samples from reference (是否体检的健康人)."""
    if not os.path.exists(reference_path):
        raise FileNotFoundError(f"Reference file not found: {reference_path}")
    df = pd.read_parquet(reference_path)
    health_col = "是否体检的健康人"
    if health_col not in df.columns:
        raise ValueError(f"Reference must contain {health_col}")
    if "age" in df.columns:
        df = df[(df["age"] >= 0) & (df["age"] <= 100)].copy()
    healthy_mask = df[health_col] == True
    df_healthy = df.loc[healthy_mask].copy()
    if "age" in df_healthy.columns:
        df_healthy["age"] = df_healthy["age"] / 100.0
    return df_healthy


def main():
    print("=" * 80)
    print("Train and export JAK2 model")
    print("=" * 80)

    # Load percentile data
    print("\nLoading percentile data...")
    df_all, feature_cols = load_percentile_data_all(PERCENTILE_DATA_PATH)
    print(f"  Shape: {df_all.shape}, features: {len(feature_cols)}")

    # Load JAK2 labels
    print("\nLoading JAK2 labels...")
    df_with_genes, aa_col = load_JAK2_labels(GENE_PARQUET_PATH, df_all)
    print(f"  Merged: {len(df_with_genes)} samples")

    # Train model on full data
    print("\nTraining JAK2 model...")
    df_valid = df_with_genes[df_with_genes[aa_col] != 2].copy()
    X = df_valid[feature_cols].fillna(0).values
    y = df_valid[aa_col].values
    pos = (y == 1).sum()
    neg = (y == 0).sum()
    scale_pos_weight = neg / pos

    model = xgb.XGBClassifier(
        n_estimators=XGB_N_ESTIMATORS,
        max_depth=XGB_MAX_DEPTH,
        learning_rate=XGB_LEARNING_RATE,
        min_child_weight=XGB_MIN_CHILD_WEIGHT,
        gamma=XGB_GAMMA,
        subsample=XGB_SUBSAMPLE,
        colsample_bytree=XGB_COLSAMPLE_BYTREE,
        reg_alpha=XGB_REG_ALPHA,
        reg_lambda=XGB_REG_LAMBDA,
        scale_pos_weight=scale_pos_weight,
        eval_metric="auc",
        verbosity=0,
        random_state=RANDOM_STATE,
        tree_method="hist",
    )
    model.fit(X, y)
    print("  Model trained")

    # Load reference healthy and compute median + QuantileTransformer
    print("\nLoading reference healthy samples...")
    df_healthy = load_reference_healthy(REFERENCE_DATA_PATH)
    print(f"  Healthy samples (before filter): {len(df_healthy)}")

    features_to_transform = [c for c in feature_cols if c != "age"]
    available_in_ref = [c for c in features_to_transform if c in df_healthy.columns]
    missing = [c for c in features_to_transform if c not in df_healthy.columns]
    if missing:
        print(f"  Warning: {len(missing)} features missing in reference: {missing[:5]}...")

    # Remove healthy samples with feature missing rate > 70%
    if len(available_in_ref) > 0:
        sample_missing_rates = (
            df_healthy[available_in_ref].isna().sum(axis=1) / len(available_in_ref)
        )
        keep_mask = sample_missing_rates <= HEALTHY_MISSING_RATE_THRESHOLD
        df_healthy = df_healthy.loc[keep_mask].copy()
        n_removed = (~keep_mask).sum()
        print(f"  Removed {n_removed} samples with missing rate > {HEALTHY_MISSING_RATE_THRESHOLD*100:.0f}%")
    print(f"  Healthy samples (after filter): {len(df_healthy)}")

    # Compute median from filtered healthy samples
    median_values = {}
    for col in INPUT_FEATURES:
        if col in df_healthy.columns:
            m = df_healthy[col].median()
            median_values[col] = float(m) if not pd.isna(m) else 0.0
        else:
            median_values[col] = 0.0

    # Fill healthy data with median, then fit QuantileTransformer
    X_healthy_df = df_healthy[available_in_ref].copy()
    for col in available_in_ref:
        if X_healthy_df[col].isna().any():
            X_healthy_df[col] = X_healthy_df[col].fillna(median_values[col])
    X_healthy = X_healthy_df.values

    qt = QuantileTransformer(
        output_distribution="uniform",
        random_state=42,
        n_quantiles=min(1000, len(X_healthy)),
    )
    qt.fit(X_healthy)
    print("  QuantileTransformer fitted on median-filled healthy data")

    # Save artifacts
    model_path = os.path.join(ARTIFACTS_DIR, "JAK2_model.joblib")
    qt_path = os.path.join(ARTIFACTS_DIR, "JAK2_quantile_transformer.joblib")
    params_path = os.path.join(ARTIFACTS_DIR, "JAK2_preprocess_params.json")

    dump(model, model_path)
    dump(qt, qt_path)
    params = {
        "median_values": median_values,
        "feature_cols": feature_cols,
        "features_for_qt": available_in_ref,
        "INPUT_FEATURES": INPUT_FEATURES,
    }
    with open(params_path, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2, ensure_ascii=False)

    print(f"\nSaved artifacts to {ARTIFACTS_DIR}:")
    print(f"  - JAK2_model.joblib")
    print(f"  - JAK2_quantile_transformer.joblib")
    print(f"  - JAK2_preprocess_params.json")
    print("Done.")


if __name__ == "__main__":
    main()
