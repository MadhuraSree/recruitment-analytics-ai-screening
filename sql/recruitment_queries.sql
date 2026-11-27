-- Recruitment Analytics SQL queries
-- Run these against outputs/recruitment.db after running: python analysis.py

-- 1. Applicants per job
SELECT j.job_title, COUNT(a.applicant_id) AS total_applicants
FROM jobs j LEFT JOIN applicants a ON j.job_id = a.job_id
GROUP BY j.job_id, j.job_title
ORDER BY total_applicants DESC;

-- 2. Applicants by source
SELECT source, COUNT(*) AS applicants
FROM applicants
GROUP BY source
ORDER BY applicants DESC;

-- 3. Source of hire
SELECT source, COUNT(*) AS hired_candidates
FROM applicants
WHERE status = 'Hired'
GROUP BY source
ORDER BY hired_candidates DESC;

-- 4. Average time to hire
SELECT j.job_title, ROUND(AVG(a.days_to_hire), 1) AS avg_days_to_hire
FROM applicants a
JOIN jobs j ON a.job_id = j.job_id
WHERE a.status = 'Hired' AND a.days_to_hire IS NOT NULL
GROUP BY j.job_title;

-- 5. Offer acceptance rate
SELECT SUM(offer_accepted) AS accepted_offers,
       SUM(offer_made) AS offers_made,
       ROUND(100.0 * SUM(offer_accepted) / NULLIF(SUM(offer_made), 0), 1)
         AS acceptance_rate_pct
FROM applicants;

-- 6. AI screening score band vs hiring outcome
SELECT CASE
         WHEN ai_screening_score >= 80 THEN 'High'
         WHEN ai_screening_score >= 60 THEN 'Medium'
         ELSE 'Low'
       END AS score_band,
       COUNT(*) AS applicants,
       SUM(CASE WHEN status = 'Hired' THEN 1 ELSE 0 END) AS hired
FROM applicants
GROUP BY score_band;
