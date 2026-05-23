# Order Transcription Bidirectional Validation Engine

## Project Overview

**Order Transcription Validator** is a practical tool for hospital nursing departments, designed to align HIS (Hospital Information System) orders with nursing execution records, automatically detect dosage, route, and frequency transcription errors, and support medication name mismatch detection.

Core Features:
- **Bidirectional Data Alignment**: Aligns HIS orders with nursing execution records by patient_id + visit_id + order_no
- **Multi-dimensional Rule Validation**: Dosage deviation validation (default 10% threshold), route standardization validation, frequency standardization validation
- **Medication Name Mismatch Detection**: Drug name similarity detection based on edit distance
- **Weak LLM Assistance**: Drug alias semantic matching (optional, requires API Key configuration)
- **Multi-format Output**: CLI color reports + HTML visualization

## Quick Start

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Generate Simulated Data

```bash
python -m src.data_simulator --output data/
```

### Run Validation

```bash
python -m src --data-dir data/ --threshold 0.1
```

### Generate HTML Report

```bash
ts-node bin/cli.ts --input data/sample.csv --output report.html --format html
```

## Project Structure

```
order-transcription-validator/
├── src/                    # Python Core Engine
│   ├── adapters/           # Data Adapter Layer
│   ├── engine/             # Rule Engine
│   └── cli_reporter.py      # CLI Report Generator
├── bin/                    # TypeScript CLI
│   └── cli.ts
├── lib/                    # TypeScript Library
│   └── html_generator.ts
├── data/                   # Data Directory
├── templates/              # Configuration Templates
└── tests/                  # Test Cases
```

## Configuration

Edit `templates/config.yaml` to customize:
- Dosage threshold (default 10%)
- Route standardization mapping
- Frequency standardization mapping
- Department mapping

## Output Field Description

| Field | Description |
|-------|-------------|
| patient_id | Patient ID |
| visit_id | Visit ID |
| order_no | Order Number |
| error_type | Error type (dosage/route/frequency/name_mismatch) |
| deviation_rate | Deviation rate |
| severity | Severity level (normal/warning/error) |

## Tech Stack

- **Python**: Core Engine + Data Model + Rule Engine
- **TypeScript/Node.js**: CLI + HTML Visualization
- **Rich**: CLI Color Output

## Use Cases

- Quick identification of transcription errors before ward rounds for head nurses
- Batch quality control by nursing department
- Training assistant for new nurses
- Reference for department performance assessment

---

## Support the Author

If you find this project helpful, feel free to buy me a coffee! ☕

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Chain | Address |
|-------|---------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
