# JAK2 Score Calculator exe 使用说明

## 一、运行 exe 的方法

1. 按 `Win + R`，输入 `cmd`，回车打开命令提示符
2. 进入 exe 所在目录，例如：
   ```cmd
   cd /d D:\JAK2-ScoreCalculator
   ```
3. 执行计算命令：

   **Excel 输入：**
   ```cmd
   JAK2_ScoreCalculator.exe --input "输入文件.xlsx" --output "输出结果.xlsx"
   ```

   **CSV 输入：**
   ```cmd
   JAK2_ScoreCalculator.exe --input "输入文件.csv" --output "输出结果.csv"
   ```

4. 若患者 ID 列名不是 `pid`，可指定：
   ```cmd
   JAK2_ScoreCalculator.exe --input 输入.xlsx --output 结果.xlsx --id-col 患者编号
   ```

**注意**：exe 需与 `artifacts/` 目录、`column_mapping.json` 放在同一目录（若构建时已打包则无需）。

---

## 二、所需表格格式

### 文件格式

支持 **CSV** 或 **Excel**（.xlsx/.xls）。列名可使用标准名或别名，缺失列自动用健康人中位数填充。

### 必需列及全部 62 个指标（标准列名与支持的别名）

**必需列**：`pid`（患者 ID，用于标识，可用 `--id-col` 指定其他列名）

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

### 示例表格

| pid | age | bmi | ALT | AST | HbA1c | HDL_C | LDL_C | TG | TC | CRP | WBC | RBC | Hb | PLT |
|-----|-----|-----|-----|-----|-------|-------|-------|-----|-----|-----|-----|-----|-----|-----|
| P001 | 45 | 22.5 | 18 | 20 | 5.2 | 1.3 | 2.9 | 1.1 | 4.8 | 0.3 | 6.2 | 4.5 | 140 | 220 |
| P002 | 52 | 24.1 | 25 | 28 | 5.8 | 1.1 | 3.2 | 1.5 | 5.2 | 0.5 | 7.1 | 4.8 | 145 | 195 |

- **列顺序**：不限，程序会自动识别
- **缺失列**：自动用健康人中位数填充
