"""
Recruitment Analytics & AI Screening Performance Dashboard
Run from the project root: python analysis.py
The included dataset is synthetic and intended for portfolio demonstration.
"""
from pathlib import Path
import sqlite3
import pandas as pd  # type: ignore[reportMissingModuleSource]
import matplotlib.pyplot as plt  # type: ignore[reportMissingModuleSource]

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUTPUT = ROOT / "outputs"
OUTPUT.mkdir(exist_ok=True)

def load_and_clean():
    applicants = pd.read_csv(DATA / "applicants.csv")
    jobs = pd.read_csv(DATA / "jobs.csv")

    applicants = applicants.drop_duplicates(subset=["applicant_id"])
    applicants["application_date"] = pd.to_datetime(applicants["application_date"], errors="coerce")
    applicants["hire_date"] = pd.to_datetime(applicants["hire_date"], errors="coerce")
    applicants["ai_screening_score"] = pd.to_numeric(
        applicants["ai_screening_score"], errors="coerce"
    )
    applicants["ai_screening_score"] = applicants["ai_screening_score"].fillna(
        applicants["ai_screening_score"].median()
    )
    applicants["source"] = applicants["source"].fillna("").str.strip()
    applicants.loc[applicants["source"] == "", "source"] = "Unknown"
    applicants["days_to_hire"] = (
        applicants["hire_date"] - applicants["application_date"]
    ).dt.days
    return applicants, jobs

def create_database(applicants, jobs):
    db_path = OUTPUT / "recruitment.db"
    with sqlite3.connect(db_path) as conn:
        applicants.to_sql("applicants", conn, if_exists="replace", index=False)
        jobs.to_sql("jobs", conn, if_exists="replace", index=False)
    return db_path

def run_sql_reports(db_path):
    queries = {
        "applicants_per_job": """
            SELECT j.job_title, COUNT(a.applicant_id) AS total_applicants
            FROM jobs j LEFT JOIN applicants a ON j.job_id = a.job_id
            GROUP BY j.job_id, j.job_title ORDER BY total_applicants DESC;
        """,
        "source_of_hire": """
            SELECT source, COUNT(*) AS hired_candidates
            FROM applicants WHERE status = 'Hired'
            GROUP BY source ORDER BY hired_candidates DESC;
        """,
        "average_time_to_hire": """
            SELECT j.job_title, ROUND(AVG(a.days_to_hire), 1) AS avg_days_to_hire
            FROM applicants a JOIN jobs j ON a.job_id = j.job_id
            WHERE a.status = 'Hired' AND a.days_to_hire IS NOT NULL
            GROUP BY j.job_title ORDER BY avg_days_to_hire;
        """,
        "offer_acceptance": """
            SELECT SUM(offer_accepted) AS accepted_offers,
                   SUM(offer_made) AS offers_made,
                   ROUND(100.0 * SUM(offer_accepted) / NULLIF(SUM(offer_made), 0), 1)
                       AS acceptance_rate_pct
            FROM applicants;
        """,
        "ai_score_vs_outcome": """
            SELECT CASE
                     WHEN ai_screening_score >= 80 THEN 'High (80-100)'
                     WHEN ai_screening_score >= 60 THEN 'Medium (60-79)'
                     ELSE 'Low (0-59)'
                   END AS score_band,
                   COUNT(*) AS applicants,
                   SUM(CASE WHEN status = 'Hired' THEN 1 ELSE 0 END) AS hired
            FROM applicants GROUP BY score_band
            ORDER BY score_band;
        """
    }
    results={}
    with sqlite3.connect(db_path) as conn:
        for name, query in queries.items():
            results[name] = pd.read_sql_query(query, conn)
    return results

def create_charts(applicants, results):
    # Applicants by job
    ax = results["applicants_per_job"].plot(
        x="job_title", y="total_applicants", kind="bar", legend=False,
        title="Applicants per Job", rot=35
    )
    ax.set_xlabel("Job title"); ax.set_ylabel("Applicants")
    plt.tight_layout(); plt.savefig(OUTPUT/"applicants_per_job.png", dpi=150); plt.close()

    # Candidate sources
    source_data = applicants.groupby("source").size().sort_values(ascending=False)
    ax = source_data.plot(kind="bar", title="Applicants by Source", rot=25)
    ax.set_xlabel("Source"); ax.set_ylabel("Applicants")
    plt.tight_layout(); plt.savefig(OUTPUT/"applicants_by_source.png", dpi=150); plt.close()

    # AI score distribution by outcome
    applicants.boxplot(column="ai_screening_score", by="status", rot=30)
    plt.title("AI Screening Scores by Recruitment Status")
    plt.suptitle(""); plt.xlabel("Recruitment status"); plt.ylabel("AI screening score")
    plt.tight_layout(); plt.savefig(OUTPUT/"ai_score_by_status.png", dpi=150); plt.close()

def export_reports(applicants, jobs, results):
    with pd.ExcelWriter(OUTPUT/"recruitment_analysis.xlsx", engine="openpyxl") as writer:
        applicants.to_excel(writer, sheet_name="Clean Applicants", index=False)
        jobs.to_excel(writer, sheet_name="Jobs", index=False)
        for name, df in results.items():
            df.to_excel(writer, sheet_name=name[:31], index=False)

    total = len(applicants)
    hired = int((applicants["status"] == "Hired").sum())
    avg_days = applicants.loc[applicants["status"]=="Hired","days_to_hire"].mean()
    offer_made = int(applicants["offer_made"].sum())
    accepted = int(applicants["offer_accepted"].sum())
    acceptance = (accepted / offer_made * 100) if offer_made else 0
    report = f"""RECRUITMENT ANALYTICS - SUMMARY
================================
Dataset: Synthetic portfolio dataset
Unique applicants analysed: {total}
Hired candidates: {hired}
Average time to hire (days): {avg_days:.1f}
Offers made: {offer_made}
Offers accepted: {accepted}
Offer acceptance rate: {acceptance:.1f}%

See the Excel workbook and PNG charts in this outputs folder.
Interpret AI score patterns carefully: a score is not proof of fairness or job performance.
"""
    (OUTPUT/"summary_report.txt").write_text(report, encoding="utf-8")

def main():
    applicants, jobs = load_and_clean()
    db_path = create_database(applicants, jobs)
    results = run_sql_reports(db_path)
    create_charts(applicants, results)
    export_reports(applicants, jobs, results)
    print("Analysis complete. Open the outputs folder for the reports and charts.")
    for name, frame in results.items():
        print(f"\n{name.replace('_', ' ').title()}\n{frame.to_string(index=False)}")

if __name__ == "__main__":
    main()
