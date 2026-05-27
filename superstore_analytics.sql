-- =====================================================================
-- GLOBAL SUPERSTORE: PROFESSIONAL SQL ANALYTICS
-- 25 Advanced Queries for Data Analytics Portfolio
-- Author: Senior Data Analyst | Date: May 2026
-- =====================================================================

-- =====================================================================
-- QUERY 1: Annual Performance Summary (KPI Dashboard)
-- =====================================================================
SELECT 
    Year,
    SUM(Sales) AS Total_Revenue,
    SUM(Profit) AS Total_Profit,
    ROUND(SUM(Profit) / NULLIF(SUM(Sales), 0) * 100, 2) AS Profit_Margin_Pct,
    COUNT(DISTINCT [Order.ID]) AS Total_Orders,
    COUNT(DISTINCT [Customer.ID]) AS Active_Customers,
    SUM(Quantity) AS Total_Units
FROM superstore
GROUP BY Year
ORDER BY Year;

-- =====================================================================
-- QUERY 2: Year-over-Year Revenue Growth (Window Function)
-- =====================================================================
WITH yearly AS (
    SELECT Year, SUM(Sales) AS Revenue
    FROM superstore
    GROUP BY Year
)
SELECT 
    Year,
    Revenue,
    LAG(Revenue) OVER (ORDER BY Year) AS Prev_Year_Revenue,
    ROUND((Revenue - LAG(Revenue) OVER (ORDER BY Year)) 
        / NULLIF(LAG(Revenue) OVER (ORDER BY Year), 0) * 100, 1) AS YoY_Growth_Pct
FROM yearly;

-- =====================================================================
-- QUERY 3: Monthly Sales Trend with Cumulative Running Total
-- =====================================================================
SELECT 
    FORMAT([Order.Date], 'yyyy-MM') AS Month,
    SUM(Sales) AS Monthly_Revenue,
    SUM(SUM(Sales)) OVER (ORDER BY FORMAT([Order.Date], 'yyyy-MM')) AS Cumulative_Revenue,
    AVG(Sales) AS Avg_Order_Revenue,
    COUNT(DISTINCT [Order.ID]) AS Orders
FROM superstore
GROUP BY FORMAT([Order.Date], 'yyyy-MM')
ORDER BY Month;

-- =====================================================================
-- QUERY 4: Top 10 Customers by Lifetime Value
-- =====================================================================
SELECT TOP 10
    [Customer.ID],
    [Customer.Name],
    SUM(Sales) AS Lifetime_Revenue,
    SUM(Profit) AS Lifetime_Profit,
    COUNT(DISTINCT [Order.ID]) AS Order_Count,
    ROUND(SUM(Sales) / COUNT(DISTINCT [Order.ID]), 2) AS Avg_Order_Value,
    MIN([Order.Date]) AS First_Order,
    MAX([Order.Date]) AS Last_Order,
    DATEDIFF(day, MIN([Order.Date]), MAX([Order.Date])) AS Customer_Lifespan_Days
FROM superstore
GROUP BY [Customer.ID], [Customer.Name]
ORDER BY Lifetime_Revenue DESC;

-- =====================================================================
-- QUERY 5: Revenue Contribution by Customer Percentile (Pareto/80-20)
-- =====================================================================
WITH customer_rev AS (
    SELECT 
        [Customer.ID],
        SUM(Sales) AS Revenue,
        NTILE(5) OVER (ORDER BY SUM(Sales) DESC) AS Revenue_Quintile
    FROM superstore
    GROUP BY [Customer.ID]
)
SELECT 
    Revenue_Quintile,
    COUNT(*) AS Customer_Count,
    SUM(Revenue) AS Total_Revenue,
    ROUND(SUM(Revenue) / (SELECT SUM(Sales) FROM superstore) * 100, 1) AS Pct_of_Total,
    ROUND(AVG(Revenue), 2) AS Avg_Revenue_Per_Customer
FROM customer_rev
GROUP BY Revenue_Quintile
ORDER BY Revenue_Quintile;

-- =====================================================================
-- QUERY 6: Category & Sub-Category Performance with Rank
-- =====================================================================
SELECT 
    Category,
    [Sub.Category],
    SUM(Sales) AS Revenue,
    SUM(Profit) AS Profit,
    ROUND(SUM(Profit) / NULLIF(SUM(Sales), 0) * 100, 1) AS Margin_Pct,
    SUM(Quantity) AS Units_Sold,
    RANK() OVER (PARTITION BY Category ORDER BY SUM(Sales) DESC) AS Revenue_Rank,
    RANK() OVER (PARTITION BY Category ORDER BY SUM(Profit) DESC) AS Profit_Rank
FROM superstore
GROUP BY Category, [Sub.Category]
ORDER BY Category, Revenue DESC;

-- =====================================================================
-- QUERY 7: Discount Impact Analysis (Profitability Destruction)
-- =====================================================================
SELECT 
    CASE 
        WHEN Discount = 0 THEN '0 - No Discount'
        WHEN Discount <= 0.1 THEN '1 - Up to 10%'
        WHEN Discount <= 0.2 THEN '2 - 10-20%'
        WHEN Discount <= 0.3 THEN '3 - 20-30%'
        WHEN Discount <= 0.5 THEN '4 - 30-50%'
        ELSE '5 - Over 50%'
    END AS Discount_Band,
    COUNT(*) AS Order_Lines,
    SUM(Sales) AS Revenue,
    SUM(Profit) AS Profit,
    ROUND(AVG(Profit), 2) AS Avg_Profit_Per_Line,
    ROUND(SUM(Profit) / NULLIF(SUM(Sales), 0) * 100, 1) AS Margin_Pct,
    ROUND(AVG(Discount) * 100, 1) AS Avg_Discount_Pct
FROM superstore
GROUP BY 
    CASE 
        WHEN Discount = 0 THEN '0 - No Discount'
        WHEN Discount <= 0.1 THEN '1 - Up to 10%'
        WHEN Discount <= 0.2 THEN '2 - 10-20%'
        WHEN Discount <= 0.3 THEN '3 - 20-30%'
        WHEN Discount <= 0.5 THEN '4 - 30-50%'
        ELSE '5 - Over 50%'
    END
ORDER BY Discount_Band;

-- =====================================================================
-- QUERY 8: Shipping Mode Efficiency Analysis
-- =====================================================================
SELECT 
    [Ship.Mode],
    COUNT(DISTINCT [Order.ID]) AS Orders,
    ROUND(COUNT(DISTINCT [Order.ID]) * 100.0 / (SELECT COUNT(DISTINCT [Order.ID]) FROM superstore), 1) AS Pct_of_Orders,
    AVG(DATEDIFF(day, [Order.Date], [Ship.Date])) AS Avg_Delivery_Days,
    ROUND(AVG([Shipping.Cost]), 2) AS Avg_Ship_Cost,
    SUM(Sales) AS Revenue,
    ROUND(SUM([Shipping.Cost]) / NULLIF(SUM(Sales), 0) * 100, 1) AS Ship_Cost_Pct_Revenue
FROM superstore
GROUP BY [Ship.Mode]
ORDER BY Avg_Delivery_Days;

-- =====================================================================
-- QUERY 9: Global Market Performance Dashboard
-- =====================================================================
SELECT 
    Market,
    COUNT(DISTINCT Country) AS Countries,
    COUNT(DISTINCT [Customer.ID]) AS Customers,
    COUNT(DISTINCT [Order.ID]) AS Orders,
    SUM(Sales) AS Revenue,
    SUM(Profit) AS Profit,
    ROUND(SUM(Profit) / NULLIF(SUM(Sales), 0) * 100, 1) AS Margin_Pct,
    ROUND(SUM(Sales) / COUNT(DISTINCT [Customer.ID]), 2) AS Revenue_Per_Customer,
    RANK() OVER (ORDER BY SUM(Sales) DESC) AS Revenue_Rank,
    RANK() OVER (ORDER BY SUM(Profit) DESC) AS Profit_Rank
FROM superstore
GROUP BY Market
ORDER BY Revenue DESC;

-- =====================================================================
-- QUERY 10: Top 20 Most Profitable Products
-- =====================================================================
SELECT TOP 20
    [Product.Name],
    Category,
    [Sub.Category],
    SUM(Sales) AS Revenue,
    SUM(Profit) AS Profit,
    SUM(Quantity) AS Units_Sold,
    ROUND(SUM(Profit) / NULLIF(SUM(Sales), 0) * 100, 1) AS Margin_Pct,
    COUNT(DISTINCT [Order.ID]) AS Times_Ordered
FROM superstore
GROUP BY [Product.Name], Category, [Sub.Category]
HAVING SUM(Sales) > 5000
ORDER BY Profit DESC;

-- =====================================================================
-- QUERY 11: Loss-Making Products (Discontinuation Candidates)
-- =====================================================================
SELECT TOP 15
    [Product.Name],
    Category,
    [Sub.Category],
    SUM(Sales) AS Revenue,
    SUM(Profit) AS Total_Loss,
    SUM(Quantity) AS Units_Sold,
    ROUND(AVG(Discount) * 100, 1) AS Avg_Discount_Pct,
    ROUND(SUM(Profit) / NULLIF(SUM(Sales), 0) * 100, 1) AS Margin_Pct
FROM superstore
GROUP BY [Product.Name], Category, [Sub.Category]
HAVING SUM(Profit) < 0
ORDER BY Total_Loss ASC;

-- =====================================================================
-- QUERY 12: Customer Cohort Retention Analysis
-- =====================================================================
WITH first_purchase AS (
    SELECT [Customer.ID], MIN(Year) AS Cohort_Year
    FROM superstore
    GROUP BY [Customer.ID]
)
SELECT 
    fp.Cohort_Year,
    s.Year AS Activity_Year,
    COUNT(DISTINCT s.[Customer.ID]) AS Active_Customers,
    s.Year - fp.Cohort_Year AS Years_Since_First_Purchase
FROM superstore s
JOIN first_purchase fp ON s.[Customer.ID] = fp.[Customer.ID]
GROUP BY fp.Cohort_Year, s.Year
ORDER BY fp.Cohort_Year, s.Year;

-- =====================================================================
-- QUERY 13: Rolling 3-Month Average Sales
-- =====================================================================
WITH monthly AS (
    SELECT 
        FORMAT([Order.Date], 'yyyy-MM') AS Month,
        SUM(Sales) AS Revenue
    FROM superstore
    GROUP BY FORMAT([Order.Date], 'yyyy-MM')
)
SELECT 
    Month,
    Revenue,
    AVG(Revenue) OVER (ORDER BY Month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS Rolling_3M_Avg,
    Revenue - AVG(Revenue) OVER (ORDER BY Month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS Deviation_From_Trend
FROM monthly
ORDER BY Month;

-- =====================================================================
-- QUERY 14: Repeat vs One-Time Customer Analysis
-- =====================================================================
WITH customer_orders AS (
    SELECT 
        [Customer.ID],
        COUNT(DISTINCT [Order.ID]) AS Order_Count,
        SUM(Sales) AS Total_Revenue,
        SUM(Profit) AS Total_Profit
    FROM superstore
    GROUP BY [Customer.ID]
)
SELECT 
    CASE WHEN Order_Count = 1 THEN 'One-Time' ELSE 'Repeat' END AS Customer_Type,
    COUNT(*) AS Customer_Count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) AS Pct_of_Customers,
    SUM(Total_Revenue) AS Revenue,
    ROUND(SUM(Total_Revenue) * 100.0 / SUM(SUM(Total_Revenue)) OVER (), 1) AS Pct_of_Revenue,
    ROUND(AVG(Total_Revenue), 2) AS Avg_Revenue,
    ROUND(AVG(Order_Count), 1) AS Avg_Orders
FROM customer_orders
GROUP BY CASE WHEN Order_Count = 1 THEN 'One-Time' ELSE 'Repeat' END;

-- =====================================================================
-- QUERY 15: Regional Performance with % of Total
-- =====================================================================
SELECT 
    Region,
    Market,
    SUM(Sales) AS Revenue,
    ROUND(SUM(Sales) * 100.0 / SUM(SUM(Sales)) OVER (), 1) AS Pct_of_Total,
    SUM(Profit) AS Profit,
    ROUND(SUM(Profit) / NULLIF(SUM(Sales), 0) * 100, 1) AS Margin_Pct,
    COUNT(DISTINCT [Customer.ID]) AS Customers,
    COUNT(DISTINCT [Order.ID]) AS Orders
FROM superstore
GROUP BY Region, Market
ORDER BY Revenue DESC;

-- =====================================================================
-- QUERY 16: Quarter-over-Quarter Growth by Category
-- =====================================================================
WITH quarterly AS (
    SELECT 
        Year,
        DATEPART(quarter, [Order.Date]) AS Quarter,
        Category,
        SUM(Sales) AS Revenue
    FROM superstore
    GROUP BY Year, DATEPART(quarter, [Order.Date]), Category
)
SELECT 
    Year, Quarter, Category, Revenue,
    LAG(Revenue) OVER (PARTITION BY Category ORDER BY Year, Quarter) AS Prev_Q_Revenue,
    ROUND((Revenue - LAG(Revenue) OVER (PARTITION BY Category ORDER BY Year, Quarter)) 
        / NULLIF(LAG(Revenue) OVER (PARTITION BY Category ORDER BY Year, Quarter), 0) * 100, 1) AS QoQ_Growth_Pct
FROM quarterly
ORDER BY Category, Year, Quarter;

-- =====================================================================
-- QUERY 17: High-Value Orders (>$5,000)
-- =====================================================================
SELECT 
    [Order.ID],
    [Customer.Name],
    Segment,
    [Order.Date],
    SUM(Sales) AS Order_Total,
    SUM(Profit) AS Order_Profit,
    ROUND(SUM(Profit) / NULLIF(SUM(Sales), 0) * 100, 1) AS Order_Margin,
    COUNT(*) AS Line_Items,
    SUM(Quantity) AS Total_Units
FROM superstore
GROUP BY [Order.ID], [Customer.Name], Segment, [Order.Date]
HAVING SUM(Sales) > 5000
ORDER BY Order_Total DESC;

-- =====================================================================
-- QUERY 18: Month-over-Month Profit Trend
-- =====================================================================
WITH monthly_profit AS (
    SELECT 
        FORMAT([Order.Date], 'yyyy-MM') AS Month,
        SUM(Profit) AS Profit,
        SUM(Sales) AS Revenue
    FROM superstore
    GROUP BY FORMAT([Order.Date], 'yyyy-MM')
)
SELECT 
    Month,
    Revenue,
    Profit,
    ROUND(Profit / NULLIF(Revenue, 0) * 100, 1) AS Margin_Pct,
    LAG(Profit) OVER (ORDER BY Month) AS Prev_Month_Profit,
    Profit - LAG(Profit) OVER (ORDER BY Month) AS MoM_Change,
    CASE WHEN Profit > 0 THEN 'Profitable' ELSE 'Loss' END AS Status
FROM monthly_profit
ORDER BY Month;

-- =====================================================================
-- QUERY 19: Product Cross-Sell / Basket Analysis
-- =====================================================================
SELECT TOP 20
    a.[Sub.Category] AS Product_A,
    b.[Sub.Category] AS Product_B,
    COUNT(DISTINCT a.[Order.ID]) AS Co_Occurrence_Count,
    ROUND(COUNT(DISTINCT a.[Order.ID]) * 100.0 / 
        (SELECT COUNT(DISTINCT [Order.ID]) FROM superstore), 1) AS Pct_of_Orders
FROM superstore a
JOIN superstore b 
    ON a.[Order.ID] = b.[Order.ID] 
    AND a.[Sub.Category] < b.[Sub.Category]
GROUP BY a.[Sub.Category], b.[Sub.Category]
HAVING COUNT(DISTINCT a.[Order.ID]) > 100
ORDER BY Co_Occurrence_Count DESC;

-- =====================================================================
-- QUERY 20: Segment × Market Profitability Matrix
-- =====================================================================
SELECT 
    Segment,
    Market,
    COUNT(DISTINCT [Customer.ID]) AS Customers,
    SUM(Sales) AS Revenue,
    SUM(Profit) AS Profit,
    ROUND(SUM(Profit) / NULLIF(SUM(Sales), 0) * 100, 1) AS Margin_Pct,
    ROUND(SUM(Sales) / COUNT(DISTINCT [Customer.ID]), 0) AS Customer_LTV
FROM superstore
GROUP BY Segment, Market
ORDER BY Segment, Revenue DESC;

-- =====================================================================
-- QUERY 21: Shipping Cost as % of Revenue by Category & Mode
-- =====================================================================
SELECT 
    Category,
    [Ship.Mode],
    COUNT(*) AS Line_Items,
    ROUND(AVG([Shipping.Cost]), 2) AS Avg_Ship_Cost,
    ROUND(AVG(Sales), 2) AS Avg_Revenue,
    ROUND(AVG([Shipping.Cost]) / NULLIF(AVG(Sales), 0) * 100, 1) AS Ship_Cost_Pct_Revenue,
    ROUND(SUM([Shipping.Cost]), 2) AS Total_Ship_Cost
FROM superstore
GROUP BY Category, [Ship.Mode]
ORDER BY Category, [Ship.Mode];

-- =====================================================================
-- QUERY 22: Weekly Seasonality Pattern
-- =====================================================================
SELECT 
    weeknum AS Week_Number,
    SUM(Sales) AS Revenue,
    SUM(Profit) AS Profit,
    COUNT(DISTINCT [Order.ID]) AS Orders,
    ROUND(AVG(Sales), 2) AS Avg_Order_Value,
    RANK() OVER (ORDER BY SUM(Sales) DESC) AS Revenue_Rank
FROM superstore
GROUP BY weeknum
ORDER BY weeknum;

-- =====================================================================
-- QUERY 23: Customer Purchase Frequency Tiers (Dense Rank)
-- =====================================================================
WITH customer_freq AS (
    SELECT 
        [Customer.ID],
        [Customer.Name],
        Segment,
        COUNT(DISTINCT [Order.ID]) AS Orders,
        SUM(Sales) AS Revenue,
        SUM(Profit) AS Profit
    FROM superstore
    GROUP BY [Customer.ID], [Customer.Name], Segment
)
SELECT 
    *,
    DENSE_RANK() OVER (PARTITION BY Segment ORDER BY Orders DESC) AS Frequency_Rank,
    NTILE(4) OVER (ORDER BY Revenue DESC) AS Revenue_Quartile,
    CASE 
        WHEN NTILE(4) OVER (ORDER BY Revenue DESC) = 1 THEN 'Platinum'
        WHEN NTILE(4) OVER (ORDER BY Revenue DESC) = 2 THEN 'Gold'
        WHEN NTILE(4) OVER (ORDER BY Revenue DESC) = 3 THEN 'Silver'
        ELSE 'Bronze'
    END AS Customer_Tier
FROM customer_freq
ORDER BY Revenue DESC;

-- =====================================================================
-- QUERY 24: 12-Month Rolling Profit Margin
-- =====================================================================
WITH monthly AS (
    SELECT 
        FORMAT([Order.Date], 'yyyy-MM') AS Month,
        SUM(Sales) AS Revenue,
        SUM(Profit) AS Profit
    FROM superstore
    GROUP BY FORMAT([Order.Date], 'yyyy-MM')
)
SELECT 
    Month,
    Revenue,
    Profit,
    ROUND(Profit / NULLIF(Revenue, 0) * 100, 1) AS Monthly_Margin,
    SUM(Revenue) OVER (ORDER BY Month ROWS BETWEEN 11 PRECEDING AND CURRENT ROW) AS Rolling_12M_Revenue,
    SUM(Profit) OVER (ORDER BY Month ROWS BETWEEN 11 PRECEDING AND CURRENT ROW) AS Rolling_12M_Profit,
    ROUND(
        SUM(Profit) OVER (ORDER BY Month ROWS BETWEEN 11 PRECEDING AND CURRENT ROW) /
        NULLIF(SUM(Revenue) OVER (ORDER BY Month ROWS BETWEEN 11 PRECEDING AND CURRENT ROW), 0) * 100, 1
    ) AS Rolling_12M_Margin_Pct
FROM monthly
ORDER BY Month;

-- =====================================================================
-- QUERY 25: Executive KPI Summary Card (Single Query)
-- =====================================================================
SELECT 
    SUM(Sales) AS Total_Revenue,
    SUM(Profit) AS Total_Profit,
    ROUND(SUM(Profit) / NULLIF(SUM(Sales), 0) * 100, 2) AS Profit_Margin_Pct,
    COUNT(DISTINCT [Order.ID]) AS Total_Orders,
    ROUND(SUM(Sales) * 1.0 / COUNT(DISTINCT [Order.ID]), 2) AS Avg_Order_Value,
    COUNT(DISTINCT [Customer.ID]) AS Total_Customers,
    ROUND(SUM(Sales) * 1.0 / COUNT(DISTINCT [Customer.ID]), 2) AS Revenue_Per_Customer,
    SUM(Quantity) AS Total_Units_Sold,
    COUNT(DISTINCT Country) AS Countries_Served,
    COUNT(DISTINCT [Product.ID]) AS Products_Offered,
    ROUND(AVG(DATEDIFF(day, [Order.Date], [Ship.Date])), 1) AS Avg_Delivery_Days,
    SUM(CASE WHEN Profit < 0 THEN 1 ELSE 0 END) AS Loss_Making_Lines,
    ROUND(SUM(CASE WHEN Profit < 0 THEN 1.0 ELSE 0 END) / COUNT(*) * 100, 1) AS Pct_Loss_Lines,
    SUM([Shipping.Cost]) AS Total_Shipping_Cost,
    ROUND(SUM([Shipping.Cost]) / NULLIF(SUM(Sales), 0) * 100, 1) AS Shipping_Cost_Pct
FROM superstore;

-- =====================================================================
-- END OF SQL ANALYTICS
-- =====================================================================
