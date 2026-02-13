#!/usr/bin/env python3
"""
从健康人数据生成少量样本的 CSV，用于测试 JAK2 推理。

Usage:
  python generate_test_sample.py [--output test_sample.csv] [--n-samples 10]
"""
import argparse
import os

import pandas as pd

# 与 train_and_export_JAK2 保持一致
REFERENCE_DATA_PATH = os.environ.get(
    "JAK2_REFERENCE_DATA_PATH",
    "/home/wuw/liusa/20260201_1 高原全部人群+JAK2相关疾病+温附一温附二其他疾病+体检健康人+胃肠道出血(basic,lab,sign)(加上5种诊断标签和体检健康人标签).parquet",
)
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
HEALTHY_MISSING_RATE_THRESHOLD = 0.7


def main():
    parser = argparse.ArgumentParser(description="从健康人数据生成测试样本 CSV")
    parser.add_argument(
        "--output", "-o",
        default="test_sample.csv",
        help="输出 CSV 路径 (default: test_sample.csv)",
    )
    parser.add_argument(
        "--n-samples", "-n",
        type=int,
        default=10,
        help="样本数量 (default: 10)",
    )
    parser.add_argument(
        "--reference",
        default=REFERENCE_DATA_PATH,
        help="参考数据 parquet 路径",
    )
    args = parser.parse_args()

    if not os.path.exists(args.reference):
        print(f"Error: Reference file not found: {args.reference}")
        print("Set JAK2_REFERENCE_DATA_PATH or use --reference")
        return 1

    print(f"Loading reference: {args.reference}")
    df = pd.read_parquet(args.reference)

    health_col = "是否体检的健康人"
    if health_col not in df.columns:
        print(f"Error: Column '{health_col}' not found")
        return 1

    df_healthy = df[df[health_col] == True].copy()
    if "age" in df_healthy.columns:
        df_healthy = df_healthy[(df_healthy["age"] >= 0) & (df_healthy["age"] <= 100)]
        # 三十岁以上
        df_healthy = df_healthy[df_healthy["age"] >= 30].copy()
        # 不处理年龄，保持原始 0-100 scale（推理时 JAK2_predictor 会自动除以 100）
    else:
        print("Warning: 'age' column not found, skipping age filter")

    print(f"Healthy samples (age >= 30): {len(df_healthy)}")

    # 过滤缺失率 > 70% 的样本（与 train 一致）
    available_features = [c for c in INPUT_FEATURES if c in df_healthy.columns]
    if len(available_features) == 0:
        print("Error: No INPUT_FEATURES found in reference")
        return 1

    sample_missing_rates = (
        df_healthy[available_features].isna().sum(axis=1) / len(available_features)
    )
    keep_mask = sample_missing_rates <= HEALTHY_MISSING_RATE_THRESHOLD
    df_healthy = df_healthy.loc[keep_mask]
    print(f"After missing rate filter (<= {HEALTHY_MISSING_RATE_THRESHOLD*100:.0f}%): {len(df_healthy)} samples")

    if len(df_healthy) < args.n_samples:
        print(f"Warning: Only {len(df_healthy)} samples available, using all")
        n_take = len(df_healthy)
    else:
        n_take = args.n_samples

    df_sample = df_healthy.head(n_take).copy()

    # 输出列：pid + 所有存在的 INPUT_FEATURES（推理默认用 pid）
    if "eid" in df_sample.columns:
        df_sample["pid"] = df_sample["eid"].astype(str)
    elif "pid" not in df_sample.columns:
        df_sample["pid"] = [f"TEST_{i+1}" for i in range(len(df_sample))]

    out_cols = ["pid"]
    for c in INPUT_FEATURES:
        if c in df_sample.columns:
            out_cols.append(c)
    df_out = df_sample[out_cols]

    df_out.to_csv(args.output, index=False)
    print(f"Saved {len(df_out)} samples to {args.output}")
    print(f"Columns: {list(df_out.columns)[:10]}... ({len(df_out.columns)} total)")
    return 0


if __name__ == "__main__":
    exit(main())
