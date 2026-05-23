# 医嘱转录双向校验引擎

## 项目简介

**医嘱转录双向校验引擎**（Order Transcription Validator）是一款面向医院护理部的实用工具，用于对齐 HIS 医嘱与护理执行记录，自动检测剂量、途径、频次转录错误，并支持张冠李戴检测。

核心功能：
- **双向数据对齐**：按 patient_id + visit_id + order_no 对齐 HIS 医嘱与护理执行记录
- **多维规则校验**：剂量偏差校验（默认 10% 阈值）、途径标准化校验、频次标准化校验
- **张冠李戴检测**：基于编辑距离的药名相似度检测
- **弱 LLM 辅助**：药物别名语义匹配（可选，需配置 API Key）
- **多格式输出**：CLI 彩色报告 + HTML 可视化

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 生成模拟数据

```bash
python -m src.data_simulator --output data/
```

### 运行校验

```bash
python -m src --data-dir data/ --threshold 0.1
```

### 生成 HTML 报告

```bash
ts-node bin/cli.ts --input data/sample.csv --output report.html --format html
```

## 项目结构

```
order-transcription-validator/
├── src/                    # Python 核心引擎
│   ├── adapters/           # 数据适配层
│   ├── engine/             # 规则引擎
│   └── cli_reporter.py      # CLI 报告生成器
├── bin/                    # TypeScript CLI
│   └── cli.ts
├── lib/                    # TypeScript 库
│   └── html_generator.ts
├── data/                   # 数据目录
├── templates/              # 配置模板
└── tests/                  # 测试用例
```

## 配置说明

编辑 `templates/config.yaml` 自定义：
- 剂量阈值（默认 10%）
- 途径标准化映射
- 频次标准化映射
- 科室映射

## 输出字段说明

| 字段 | 说明 |
|------|------|
| patient_id | 患者ID |
| visit_id | 就诊ID |
| order_no | 医嘱编号 |
| error_type | 错误类型（dosage/route/frequency/name_mismatch） |
| deviation_rate | 偏差率 |
| severity | 严重级别（normal/warning/error） |

## 技术栈

- **Python**：核心引擎 + 数据模型 + 规则引擎
- **TypeScript/Node.js**：CLI + HTML 可视化
- **Rich**：CLI 彩色输出

## 使用场景

- 护士长查房前快速定位转录差错
- 护理部批量质控
- 新护士培训辅助
- 科室绩效考核参考

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |