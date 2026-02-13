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

### 2. 推理计算 JAK2 分数

```bash
python run_JAK2_inference.py --input 医生指标表.csv --output 结果.csv
python run_JAK2_inference.py --input 医生指标表.xlsx --output 结果.xlsx
```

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

---

## 医生所需表格格式

输入文件支持 **CSV** 或 **Excel**（.xlsx/.xls）。表格需包含患者 ID 及部分检验/体征指标，缺失列会自动用健康人中位数填充。

### 必需列

| 列名（任选其一） | 说明 |
|------------------|------|
| `pid`（默认） | 患者 ID，可用 `--id-col` 指定其他列名 |
| `age` | 年龄。若为 0–100 整数会自动除以 100 |
| `sign_bmi` / `bmi` / `BMI` | 体重指数（kg/m²） |

### 完整列名（标准名及支持的别名）

以下为模型支持的全部 62 个指标。列名可使用标准名或 `column_mapping.json` 中的别名，缺失列自动用健康人中位数填充。

| 标准列名 | 支持的别名 |
|----------|------------|
| `lab_float_UA_UCR` | — |
| `lab_float_UA_UK` | — |
| `lab_float_UA_UNa` | — |
| `lab_float_Chem_ALB` | ALB、白蛋白 |
| `lab_float_Chem_ALP` | ALP、碱性磷酸酶 |
| `lab_float_Chem_ALT` | ALT、丙氨酸氨基转移酶 |
| `lab_float_ApoA` | ApoA、载脂蛋白A |
| `lab_float_ApoB` | ApoB、载脂蛋白B |
| `lab_float_Chem_AST` | AST、天冬氨酸氨基转移酶 |
| `lab_float_Chem_DBIL` | DBIL、直接胆红素 |
| `lab_float_Chem_UREA` | UREA、尿素 |
| `lab_float_Chem_Ca` | Ca、钙 |
| `lab_float_Chem_TC` | TC、总胆固醇 |
| `lab_float_Chem_CREA` | CREA、肌酐 |
| `lab_float_Chem_CRP` | CRP、C反应蛋白 |
| `lab_float_Chem_GGT` | GGT、γ-谷氨酰转移酶 |
| `lab_float_Chem_FBG` | FBG、空腹血糖 |
| `lab_float_Chem_HbA1c` | HbA1c、糖化血红蛋白 |
| `lab_float_Chem_HDL_C` | HDL_C、HDL-C、高密度脂蛋白 |
| `lab_float_IGF-1` | IGF-1 |
| `lab_float_Chem_LDL_C` | LDL_C、LDL-C、低密度脂蛋白 |
| `lab_float_Chem_P` | P、磷 |
| `lab_float_Endo_SHBG` | SHBG、性激素结合球蛋白 |
| `lab_float_Chem_TBIL` | TBIL、总胆红素 |
| `lab_float_Endo_T` | T、睾酮 |
| `lab_float_Chem_TP` | TP、总蛋白 |
| `lab_float_Chem_TG` | TG、甘油三酯 |
| `lab_float_Chem_UA` | UA、尿酸 |
| `lab_float_Cystatin_C` | Cystatin C、胱抑素C |
| `lab_float_Lipoprotein A` | Lp(a)、脂蛋白(a) |
| `lab_float_Vitamin_D` | Vitamin D、维生素D |
| `lab_float_CBC_WBC` | WBC、白细胞 |
| `lab_float_CBC_RBC` | RBC、红细胞 |
| `lab_float_CBC_Hb` | Hb、血红蛋白 |
| `lab_float_CBC_Hct` | Hct、红细胞压积 |
| `lab_float_CBC_MCV` | MCV、平均红细胞体积 |
| `lab_float_CBC_MCH` | MCH、平均红细胞血红蛋白量 |
| `lab_float_CBC_MCHC` | MCHC、平均红细胞血红蛋白浓度 |
| `lab_float_CBC_RDW` | RDW、红细胞分布宽度 |
| `lab_float_CBC_PLT` | PLT、血小板 |
| `lab_float_CBC_PCT` | PCT、血小板压积 |
| `lab_float_CBC_MPV` | MPV、平均血小板体积 |
| `lab_float_CBC_PDW` | PDW、血小板分布宽度 |
| `lab_float_Lymphocyte_count` | 淋巴细胞计数 |
| `lab_float_Monocyte_count` | 单核细胞计数 |
| `lab_float_Neutrophill_count` | 中性粒细胞计数 |
| `lab_float_Eosinophill_count` | 嗜酸性粒细胞计数 |
| `lab_float_Basophill_count` | 嗜碱性粒细胞计数 |
| `lab_float_CBC_LYMPH_perc` | 淋巴细胞百分比 |
| `lab_float_CBC_MONO_perc` | 单核细胞百分比 |
| `lab_float_CBC_NEUT_perc` | 中性粒细胞百分比 |
| `lab_float_CBC_EOS_perc` | 嗜酸性粒细胞百分比 |
| `lab_float_CBC_BASO_perc` | 嗜碱性粒细胞百分比 |
| `lab_float_CBC_RET_perc` | 网织红细胞百分比 |
| `lab_float_Reticulocyte_count` | 网织红细胞计数 |
| `lab_float_Mean_reticulocyte_volume` | 平均网织红细胞体积 |
| `lab_float_Mean_sphered_cell_volume` | 球形细胞平均体积 |
| `lab_float_Immature_reticulocyte_fraction` | 未成熟网织红细胞比例 |
| `lab_float_High_light scatter_reticulocyte percentage` | 高光散射网织红细胞百分比 |
| `lab_float_High_light scatter_reticulocyte_count` | 高光散射网织红细胞计数 |
| `sign_bmi` | bmi、BMI、体重指数 |
| `age` | 年龄 |

### 标准列名示范表格

以下为使用**标准列名**的示范表格（部分常用列，缺失列会自动用健康人中位数填充）：

| pid | age | sign_bmi | lab_float_Chem_ALT | lab_float_Chem_AST | lab_float_Chem_HbA1c | lab_float_Chem_HDL_C | lab_float_Chem_LDL_C | lab_float_Chem_TG | lab_float_Chem_TC | lab_float_Chem_CRP | lab_float_CBC_WBC | lab_float_CBC_RBC | lab_float_CBC_Hb | lab_float_CBC_PLT |
|-----|-----|----------|--------------------|--------------------|----------------------|----------------------|----------------------|-------------------|-------------------|--------------------|-------------------|-------------------|------------------|-------------------|
| P001 | 0.45 | 22.5 | 19 | 21 | 5.5 | 1.27 | 2.88 | 1.22 | 4.89 | 0.2 | 6.1 | 4.72 | 143 | 228 |
| P002 | 0.52 | 24.1 | 25 | 28 | 5.8 | 1.1 | 3.2 | 1.5 | 5.2 | 0.5 | 7.1 | 4.8 | 145 | 195 |

> **说明**：`age` 若为 0–100 整数（如 45、52），程序会自动除以 100 转为 0.45、0.52。上表已使用转换后数值。

### 别名示范表格（简化列名）

使用 `column_mapping.json` 支持的别名时，表格可简化为：

| pid | age | bmi | ALT | AST | HbA1c | HDL_C | LDL_C | TG | TC | CRP | WBC | RBC | Hb | PLT |
|-----|-----|-----|-----|-----|-------|-------|-------|-----|-----|-----|-----|-----|-----|-----|
| P001 | 45 | 22.5 | 18 | 20 | 5.2 | 1.3 | 2.9 | 1.1 | 4.8 | 0.3 | 6.2 | 4.5 | 140 | 220 |
| P002 | 52 | 24.1 | 25 | 28 | 5.8 | 1.1 | 3.2 | 1.5 | 5.2 | 0.5 | 7.1 | 4.8 | 145 | 195 |

- **列顺序**：不限，程序会自动识别
- **缺失列**：自动用健康人中位数填充
