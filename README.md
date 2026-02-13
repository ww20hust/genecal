# JAK2 Score Calculator

JAK2 基因分数计算工具。医生输入指标表格（CSV/Excel），自动完成 percentile transform 和 JAK2 分数计算。

## 环境要求

- Python 3.8+
- 依赖见 `requirements.txt`

## 安装

```bash
pip install -r requirements.txt
```

## 使用

### 1. 训练并生成 artifacts（首次或更新模型时）

在 pheno2gene 项目环境下运行：

```bash
# 设置数据路径（如需要）
export PHENO2GENE_PROJECT_ROOT=/path/to/pheno2gene
export JAK2_REFERENCE_DATA_PATH=/path/to/参考数据.parquet  # 含"是否体检的健康人"列

python train_and_export_JAK2.py
```

生成 `artifacts/` 目录下的模型与预处理参数。

### 2. 生成测试样本（可选）

从健康人数据抽取少量样本用于测试：

```bash
python generate_test_sample.py --output test_sample.csv --n-samples 10
```

### 3. 推理计算 JAK2 分数

```bash
python run_JAK2_inference.py --input 医生指标表.csv --output 结果.csv
python run_JAK2_inference.py --input test_sample.csv --output test_result.csv
```

### 4. 输入表格要求

- 至少包含部分 `INPUT_FEATURES` 中的指标
- 缺失值会用健康人 median 自动填充
- ID 列默认 `pid`，可用 `--id-col` 指定
- `age` 若为 0–100 整数，会自动除以 100
- 列名支持标准名或 `column_mapping.json` 中的别名

## 打包为 exe

本项目配置了 GitHub Actions，在 push 到 `main` 分支后自动在 Windows 环境构建 exe。

1. 将本目录同步到 GitHub 仓库
2. 确保 `artifacts/` 已生成并提交（或通过 Release 分发）
3. 在 Actions 页面下载构建产物 `JAK2-ScoreCalculator-Windows`

分发时需将 exe 与 `artifacts/` 目录放在同一目录下运行。

## 文件结构

```
JAK2-ScoreCalculator/
├── train_and_export_JAK2.py   # 训练并导出
├── generate_test_sample.py    # 从健康人数据生成测试样本
├── JAK2_predictor.py           # 推理封装
├── run_JAK2_inference.py       # CLI 入口
├── column_mapping.json         # 列名映射
├── requirements.txt
├── artifacts/                  # 训练后生成
│   ├── JAK2_model.joblib
│   ├── JAK2_quantile_transformer.joblib
│   └── JAK2_preprocess_params.json
└── .github/workflows/build-exe.yml
```
