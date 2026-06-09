# College Assignment Submission: E-Commerce Sales Performance Analysis & Forecasting

> [!NOTE]
> **Course Module:** Data Science & Business Analytics  
> **Topic:** End-to-End E-Commerce Sales Performance Analysis, Visualizations, and Business Forecasting  
> **Duration/Scope:** Individual Project Assignment

---

## 1. Executive Summary

In today’s competitive digital marketplace, data-driven decisions are the cornerstone of sustainable growth and profitability. This project analyzes an e-commerce transaction dataset spanning three years (January 2023 to December 2025) containing transaction records, customer segments, regional demographics, product details, financial metrics, and payment methods. 

Through a structured, five-stage data science workflow, we successfully:
1. Preprocessed and cleaned **5,075 raw records** to produce a robust dataset of **4,995 records**.
2. Analyzed sales across multiple dimensions (categories, customer segments, regions, products).
3. Developed **9 interactive exploratory visualizations** to extract hidden trends.
4. Built a **predictive forecasting model** to project monthly sales for the upcoming six months.
5. Formulated **6 data-driven strategic business recommendations** to optimize margins and drive revenue.

```mermaid
graph TD
    A[Data Overview & Schema] --> B[Data Cleaning & Feature Engineering]
    B --> C[Exploratory Data Analysis - EDA]
    C --> D[Data Visualizations & Interpretations]
    D --> E[Predictive Sales Forecasting]
    E --> F[Business Insights & Recommendations]
```

---

## 2. Dataset Overview & Schema

The dataset captures transactional details of e-commerce orders, describing customer profiles, locations, purchased products, and financial outcomes. The table below represents the schema and descriptions of the attributes analyzed:

| Column Name | Data Type | Description | Key Observations / Examples |
| :--- | :--- | :--- | :--- |
| `Order_ID` | Categorical / String | Unique identifier for each order | `EC-2023-100234` |
| `Order_Date` | Temporal / Datetime | Date the transaction took place | `2023-01-01` to `2025-12-30` |
| `Customer_ID` | Categorical / String | Unique identifier for the customer | `CS-10001` |
| `Customer_Name` | String | Customer's full name | `John Smith`, `Mary Johnson` |
| `Segment` | Categorical / Factor | Market segment of the customer | `Consumer`, `Corporate`, `Home Office` |
| `Region` | Categorical / Factor | Geographic region of delivery | `East`, `West`, `Central`, `South` |
| `State` | Categorical / String | Delivery state | `California`, `New York`, `Texas`, etc. |
| `City` | Categorical / String | Delivery city | `Los Angeles`, `Chicago`, `Miami` |
| `Product_ID` | Categorical / String | Unique identifier for the product | `TEC-PHO-1004` |
| `Category` | Categorical / Factor | High-level product category | `Technology`, `Furniture`, `Office Supplies` |
| `Sub_Category` | Categorical / Factor | Low-level product category | `Phones`, `Chairs`, `Binders`, `Copiers` |
| `Product_Name` | String | Commercial name of the product | `iPhone 15`, `Ergonomic Office Chair` |
| `Sales` | Numerical (Continuous) | Gross revenue generated from the order | USD ($) |
| `Quantity` | Numerical (Integer) | Units of product purchased | Range: 1 to 50 (post-cleaning) |
| `Discount` | Numerical (Continuous) | Discount percentage applied | 0.0% to 50.0% |
| `Profit` | Numerical (Continuous) | Net profit margins generated | USD ($) |
| `Payment_Method` | Categorical / Factor | Customer's payment method | `Credit Card`, `PayPal`, `Debit Card`, `CoD` |

---

## 3. Data Preprocessing & Cleaning Pipeline

Before performing analysis, the raw dataset was inspected to identify data quality issues such as duplicates, missing values, illogical entries, and extreme outliers. 

> [!WARNING]
> Failing to address data quality issues leads to "Garbage In, Garbage Out." Outliers distort average values, duplicates artificially inflate revenue metrics, and missing values disrupt modeling libraries.

Below is the step-by-step cleaning pipeline applied to the dataset:

### Step 1: Handling Duplicate Records
Identical records represent duplicate entries in the database. A total of **71 duplicate rows** were identified and deleted using the pandas `.drop_duplicates()` method, reducing the dataset size and preventing double-counting.

### Step 2: Removing Sales Anomalies
A transaction cannot have a negative sales value. We identified **5 negative sales values** which represent either refund-entry errors or systematic database glitches. These rows were filtered out using `df = df[df['Sales'] >= 0]`.

### Step 3: Removing Outlier Quantities
Quantity values should represent typical consumer and business purchase volumes. We found **4 extreme quantity values** exceeding 50 units (specifically, typo entries like `500` instead of `5`). These records were removed to prevent distortion of order sizes using `df = df[df['Quantity'] <= 50]`.

### Step 4: Missing Segment Imputation
There were **50 missing values** in the `Segment` column. Since `Segment` is a categorical variable, we used **mode imputation** (filling missing values with the most frequent segment: `Corporate` / `Consumer`) to avoid deleting valuable records.

### Step 5: Missing Customer Name Imputation
**25 missing customer names** were filled with a placeholder value: `"Unknown Customer"`. This retains the financial details of the order while acknowledging the missing demographic information.

### Step 6: Missing Profit Imputation
**40 missing values** in the `Profit` column were imputed. Rather than using a simple average of the entire dataset, we calculated the **average profit margin by category** (Technology, Furniture, Office Supplies) and applied it to the respective order's `Sales` value:
$$\text{Imputed Profit} = \text{Order Sales} \times \text{Average Profit Margin}_{\text{Category}}$$
This ensures the imputed profit matches the economic characteristics of the product.

### Step 7: Feature Engineering
To enable rich analysis, we derived several new variables:
- **`Year` & `Month`**: Extracted from `Order_Date` to identify seasonality.
- **`Month_Year`**: Combined string representing year and month (e.g., `2024-05`) for sequential time-series plotting.
- **`Profit_Margin`**: Defined as $\frac{\text{Profit}}{\text{Sales}}$ to evaluate profitability relative to pricing.
- **`Sales_per_Unit`**: Defined as $\frac{\text{Sales}}{\text{Quantity}}$ to measure average unit price.

### Data Preprocessing Summary Table

| Step | Cleaning Action | Records Affected | Rationale |
| :--- | :--- | :--- | :--- |
| **Initial Rows** | None | 5,075 | Raw starting size of the database. |
| **Duplicates** | Dropped identical rows | 71 | Prevent artificial inflation of revenue and volume. |
| **Negative Sales** | Dropped rows where Sales < 0 | 5 | Clean out system return/refund errors. |
| **Extreme Quantity** | Dropped rows where Quantity > 50 | 4 | Exclude outlier quantities that represent database typos. |
| **Missing Segment** | Imputed with Mode Segment | 50 | Retain financial records with missing demographic tags. |
| **Missing Customer** | Filled with "Unknown Customer" | 25 | Document missing client details without data loss. |
| **Missing Profit** | Imputed via Category-Average Margin | 40 | Recover profit estimates using product category economics. |
| **Cleaned Rows** | None | 4,995 | Final clean dataset available for EDA and modeling. |

---

## 4. Exploratory Data Analysis (EDA) & Visualizations

In this section, we analyze the cleaned dataset to identify revenue drivers, seasonal cycles, profitability distributions, and demographic splits. Below are the key visualizations generated from the dataset, along with detailed interpretations.

### Visualizations Dashboard

* **A. Revenue by Product Category (`charts/sales_by_category.png`):** Technology is the dominant driver of revenue, exceeding \$2.5 million, followed by Furniture and Office Supplies.
* **B. Sales by Customer Segment (`charts/sales_by_segment.png`):** The Corporate segment generates the highest sales volume, followed closely by Home Office, and then Consumer.
* **C. Top 10 Products by Sales (`charts/top_products_by_sales.png`):** High-ticket, professional-grade machinery—such as the Canon ImageRunner, 3D Printer Pro, and HP LaserJet Pro—lead the product charts.
* **D. Monthly Sales and Profit Trend (`charts/monthly_sales_profit_trend.png`):** Sales and profits move in tandem, revealing strong seasonal peaks in November and December.
* **E. Profit Margin Distribution by Category (`charts/profit_margin_by_category.png`):** Technology and Office Supplies exhibit higher, more stable profit margins (around 35-40%), while Furniture margins are lower and exhibit wider spread.
* **F. Payment Method Distribution (`charts/payment_method_distribution.png`):** Payment methods are highly balanced, each commanding roughly 24% to 26% of transactions.
* **G. Sales by Geographic Region (`charts/sales_by_region.png`):** The regions perform relatively evenly, though the East and West lead Central and South.
* **H. Correlation Analysis (`charts/correlation_matrix.png`):** Shows a strong positive correlation between Sales and Profit, and a negative correlation between Discount and Profit/Margin, confirming discounts erode profitability.

---

## 5. Predictive Analysis & Sales Forecasting

To assist in supply chain, inventory, and financial planning, we built a forecasting model to project monthly sales for the next 6 months (January 2026 to June 2026).

### Forecasting Methodology
- **Aggregation**: Historical sales data was grouped by month.
- **Model**: We utilized a **linear trend projection** (first-degree polynomial fit, $y = mx + c$) to model historical monthly sales trends.
- **Parameters**: 
  - **Slope ($m$)**: $-331.99$ USD/month
  - **Intercept ($c$)**: The baseline sales value.

### Forecast Projections (6 Months)

| Target Month | Projected Sales ($) |
| :--- | :--- |
| **January 2026** | \$90,840.76 |
| **February 2026** | \$90,508.77 |
| **March 2026** | \$90,176.78 |
| **April 2026** | \$89,844.79 |
| **May 2026** | \$89,512.80 |
| **June 2026** | \$89,180.81 |

### Interpretation
The model projects a **slight downward trend** in baseline monthly sales, decreasing by approximately **$332 per month**. This suggests that while sales remain relatively stable (hovering around $90,000 monthly), the business lacks strong structural growth. 

> [!TIP]
> This baseline forecast does not account for seasonality peaks (like the Q4 holiday surge). Managers should overlay this linear baseline with seasonal multipliers when planning inventory.

---

## 6. Strategic Business Recommendations

Based on our EDA and forecasting, we recommend the following six strategies to improve revenue and margins:

1. **Leverage the High-Performing Technology Segment:** Double down on B2B campaigns for copiers, printers, and phones. Introduce product bundling to increase the average order value.
2. **Optimize Furniture Profitability and Logistics:** Re-negotiate shipping contracts, optimize local warehousing to reduce logistics costs, and limit discounts on bulk furniture orders.
3. **Re-evaluate and Limit Aggressive Discounting:** Restrict high discounts (30%+) to clearance or slow-moving items. Implement loyalty points instead of upfront price cuts.
4. **Nurture High-Value Corporate and Home Office Clients:** Create dedicated business portals, offer tiered bulk pricing discounts, and establish dedicated account management.
5. **Establish Seasonal Inventory Controls:** Increase warehouse capacity and staff levels from October to December. Draw down inventory levels in January and February.
6. **Target Growth in Leading States:** Target digital marketing spend specifically toward high-conversion areas like Oregon, Michigan, and Massachusetts.

---

## 7. Conclusion

This project successfully demonstrates an end-to-end data science and business analytics workflow. Starting with raw transactional records, we cleaned data anomalies, engineered insightful temporal variables, analyzed trends visually, and modeled future trends. 

The analysis proves that **Technology sales and Corporate clients** are the primary growth engines of the firm, whereas **Furniture margins and discounting strategies** present areas of vulnerability. By adopting the proposed strategic recommendations, the company can address the minor downward sales trend projected by our forecasting model, protect profit margins, and maximize seasonal sales surges.
