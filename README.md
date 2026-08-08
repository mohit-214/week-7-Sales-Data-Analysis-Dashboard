# 📊 Sales Data Analysis Dashboard

A comprehensive sales data analysis system built with **pandas**, **matplotlib**, and **numpy** that loads sales data, performs various analyses, generates insights, and creates visual reports — designed for real-world business scenarios.

## ✨ Features

- **Data Loading** — Load sales data from CSV or Excel files
- **Data Cleaning** — Handle missing values, duplicates, and data type issues
- **Exploratory Data Analysis (EDA)** — Dataset overview, data quality checks
- **Key Metrics** — Total sales, average order value, top products/categories
- **Trend Analysis** — Monthly trends, growth rates, peak sales periods
- **Advanced Analysis** — Customer segmentation, cohort analysis, CLV, moving-average forecasts
- **Visualizations** — Line charts, bar charts, pie charts, and a multi-chart dashboard
- **Reporting** — Executive summaries, Excel/CSV exports, interactive HTML reports
- **CLI Interface** — Interactive menu for running different analyses

## 📁 Project Structure

```
week7-sales-analysis/
│── sales_analyzer/
│   ├── __init__.py
│   ├── data_loader.py       # Load & explore CSV/Excel data
│   ├── data_cleaner.py      # Clean & preprocess data
│   ├── analyzer.py          # Basic & advanced analysis
│   ├── visualizer.py        # Charts & dashboard generation
│   └── reporter.py          # Reports & exports
│── notebooks/
│   ├── exploration.ipynb    # Data exploration notebook
│   └── analysis.ipynb       # Full analysis notebook
│── data/
│   ├── raw/
│   │   └── sales_data.csv   # Sample sales dataset
│   ├── processed/
│   └── reports/
│── tests/
│   ├── test_data_cleaner.py
│   └── test_analyzer.py
│── requirements.txt
│── README.md
│── .gitignore
└── main.py                  # CLI entry point
```

## 🚀 Installation

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd week7-sales-analysis

# 2. Create and activate a virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

## 🏃 Usage

### Generate sample data
```bash
python main.py --generate-data
```

### Run the full analysis pipeline (recommended)
```bash
python main.py --full
```

### Run in interactive CLI mode
```bash
python main.py --interactive
```

### Use a custom data file
```bash
python main.py --data path/to/your/sales.csv --full
```

## 📦 Dependencies

- `pandas` — Data manipulation and analysis
- `matplotlib` — Data visualization
- `numpy` — Numerical computing
- `openpyxl` — Excel file export
- `jupyter` — Notebooks

## 📤 Outputs

All reports and visualizations are saved under `data/reports/`:

| Output | Description |
|--------|-------------|
| `executive_report.txt` | Text summary of key insights & recommendations |
| `analysis_results.xlsx` | All analysis results in one Excel workbook |
| `analysis_*.csv` | Individual CSV exports (top products, trends, etc.) |
| `report.html` | Interactive HTML report |
| `visuals/*.png` | Chart images (trend line, pie, bar, forecast, dashboard) |

## 🧪 Running Tests

```bash
python -m unittest discover -s tests -v
```

## 📋 Sample Output

```
📊 SALES DATA ANALYSIS REPORT
===============================

📅 Analysis Period: Jan 2024 - Dec 2024

📈 BASIC STATISTICS:
- Total Sales: $1,245,678.90
- Total Orders: 4,567
- Average Order Value: $272.84
- Unique Customers: 1,234
- Unique Products: 567

🏆 TOP PRODUCT CATEGORIES:
1. Electronics: $456,789 (36.7%)
2. Clothing: $234,567 (18.8%)
...

💰 RECOMMENDATIONS:
1. Focus marketing on Electronics category
2. Improve customer retention programs
...
```

## 📄 License

This project is for educational purposes — data analysis with pandas in week 7 of the curriculum.
