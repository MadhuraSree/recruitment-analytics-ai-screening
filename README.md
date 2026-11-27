# Recruitment Analytics & AI Screening Performance Dashboard

An end-to-end beginner-friendly data analytics portfolio project aligned with a
Data Analyst (Fresher) role in an AI recruitment company.

## What it demonstrates
- Data cleaning and preparation using Python and Pandas
- SQL analysis using SQLite: JOIN, GROUP BY, CASE, aggregate functions
- Recruitment KPIs: applicants per job, source of hire, time-to-hire and offer acceptance
- Exploratory analysis of AI screening scores against recruitment outcomes
- Excel report and charts for communicating findings

## Dataset
The CSV files in `data/` are **synthetic sample data created for this portfolio project**.
They do not represent a real company or real candidates. The script includes a few
intentional missing values and a duplicate record so the cleaning steps can be demonstrated.

## Run in VS Code

1. Install Python 3.10+ and open this folder in VS Code.
2. Open Terminal > New Terminal.
3. Create a virtual environment:

   Windows:
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```

   macOS/Linux:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

4. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
5. Run:
   ```bash
   python analysis.py
   ```
6. Open the generated `outputs/` folder. It contains:
   - `recruitment.db` - SQLite database with cleaned tables
   - `recruitment_analysis.xlsx` - cleaned data and SQL report sheets
   - `summary_report.txt` - KPI summary
   - PNG charts for applicants per job, applicant sources and AI score by status

## Project structure

```text
Recruitment_Analytics_AI_Screening/
├── data/
│   ├── applicants.csv
│   └── jobs.csv
├── sql/
│   └── recruitment_queries.sql
├── analysis.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Suggested next improvements
- Build an interactive Power BI dashboard from the Excel output.
- Add monthly hiring trend analysis.
- Evaluate screening score patterns across job roles and candidate sources.
- Add a documented fairness review; do not treat screening scores as objective truth.

## Important portfolio note
Be transparent in interviews: this is a self-directed project using synthetic data.
The AI score analysis explores association with hiring outcomes; it does not prove
that the screening model is accurate, unbiased, or causally responsible for hiring.
