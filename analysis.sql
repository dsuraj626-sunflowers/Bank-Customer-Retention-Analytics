-- SQLite 3.25+, run using python run_sql.py. Source: supplied 2025 bank CSV.
-- Q1 Validation
SELECT COUNT(*) AS customers,COUNT(DISTINCT CustomerId) AS unique_ids,
 SUM(CASE WHEN IsActiveMember NOT IN (0,1) OR Exited NOT IN (0,1) OR HasCrCard NOT IN (0,1) THEN 1 ELSE 0 END) AS invalid_binary,
 SUM(CASE WHEN NumOfProducts NOT BETWEEN 1 AND 4 OR Balance<0 OR EstimatedSalary<0 THEN 1 ELSE 0 END) AS invalid_values FROM bank;
-- Q2 Derived segmentation (thresholds calculated in analysis.py from full dataset)
DROP VIEW IF EXISTS enriched;
CREATE VIEW enriched AS SELECT *, CASE WHEN Balance >= 127644.24 THEN 1 ELSE 0 END AS HighBalance,
 CASE WHEN IsActiveMember=1 AND NumOfProducts=1 THEN 'Active low-product'
 WHEN IsActiveMember=1 THEN 'Active engaged' WHEN Balance>=127644.24 THEN 'Inactive high-balance' ELSE 'Inactive disengaged' END AS Profile,
 CASE WHEN NumOfProducts=1 THEN 'Single' ELSE 'Multiple' END AS ProductGroup,
 CASE WHEN EstimatedSalary>=100193.915 AND Balance<127644.24 THEN 'High salary / lower balance' ELSE 'Other' END AS Mismatch,
 50.0*IsActiveMember+50.0*(NumOfProducts-1)/3 AS RelationshipScore,
 CASE WHEN IsActiveMember=1 AND NumOfProducts=2 THEN 1 ELSE 0 END AS Sticky FROM bank;
-- Q3 Engagement
SELECT IsActiveMember,COUNT(*) AS n,SUM(Exited) AS churned,ROUND(100.0*AVG(Exited),2) AS churn_pct FROM enriched GROUP BY IsActiveMember;
SELECT Profile,COUNT(*) AS n,SUM(Exited) AS churned,ROUND(100.0*AVG(Exited),2) AS churn_pct FROM enriched GROUP BY Profile;
-- Q4 Product depth and interaction
SELECT NumOfProducts,COUNT(*) AS n,SUM(Exited) AS churned,ROUND(100.0*AVG(Exited),2) AS churn_pct FROM enriched GROUP BY NumOfProducts;
SELECT ProductGroup,COUNT(*) AS n,ROUND(100.0*AVG(Exited),2) AS churn_pct FROM enriched GROUP BY ProductGroup;
SELECT NumOfProducts,IsActiveMember,COUNT(*) AS n,ROUND(100.0*AVG(Exited),2) AS churn_pct FROM enriched GROUP BY NumOfProducts,IsActiveMember;
-- Q5 Financial commitment
SELECT HighBalance,IsActiveMember,COUNT(*) AS n,SUM(Exited) AS churned,ROUND(100.0*AVG(Exited),2) AS churn_pct FROM enriched GROUP BY HighBalance,IsActiveMember;
SELECT Mismatch,COUNT(*) AS n,ROUND(100.0*AVG(Exited),2) AS churn_pct FROM enriched GROUP BY Mismatch;
SELECT CustomerId,Geography,Balance,NumOfProducts FROM enriched WHERE HighBalance=1 AND IsActiveMember=0 AND Exited=0 ORDER BY Balance DESC;
-- Q6 Retention strength
SELECT CASE WHEN RelationshipScore<=33.333334 THEN 'Low' WHEN RelationshipScore<=66.666667 THEN 'Medium' ELSE 'High' END AS Tier,COUNT(*) AS n,ROUND(100.0*AVG(Exited),2) AS churn_pct FROM enriched GROUP BY Tier;
SELECT Sticky,COUNT(*) AS n,ROUND(100.0*AVG(Exited),2) AS churn_pct FROM enriched GROUP BY Sticky;
-- Q7 Five required KPIs
SELECT (1-AVG(CASE WHEN IsActiveMember=1 THEN 1.0*Exited END))/NULLIF(1-AVG(CASE WHEN IsActiveMember=0 THEN 1.0*Exited END),0) AS engagement_retention_ratio,
 AVG(NumOfProducts) AS product_depth_index,
 1-AVG(CASE WHEN HighBalance=1 THEN 1.0*IsActiveMember END) AS high_balance_disengagement_rate,
 1-AVG(CASE WHEN HasCrCard=1 THEN 1.0*Exited END) AS credit_card_stickiness_score,
 AVG(RelationshipScore) AS relationship_strength_index FROM enriched;
SELECT HasCrCard,COUNT(*) AS n,ROUND(100.0*(1-AVG(Exited)),2) AS retention_pct FROM enriched GROUP BY HasCrCard;
