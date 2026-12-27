# 🌙 Zippto Night Owl – Late-Night Food Delivery Analytics

An end-to-end business analytics project investigating late-night food delivery demand, operational performance, customer retention, refunds, and contribution profitability.

## 📌 Project Overview

Zippto Night Owl analyzes 16 weeks of food delivery transaction data to evaluate the business performance of a hypothetical late-night delivery service.

The project combines Python, SQL, data cleaning, financial analysis, and business experimentation to answer 12 key business questions and identify opportunities for improving late-night delivery operations.

## 🎯 Project Objectives

- Clean and validate raw food delivery transaction data.
- Analyze delivered orders and late-night demand.
- Compare night and day order performance.
- Evaluate city-level GMV and contribution profitability.
- Analyze customer repeat behavior and refund rates.
- Evaluate the free-delivery experiment.
- Calculate operational costs and contribution margins.
- Present findings through analytical reports and visualizations.

## 🛠️ Technologies Used

- **Programming:** Python
- **Data Analysis:** Pandas, NumPy
- **Database:** SQLite
- **SQL:** Analytical queries and business reporting
- **Visualization:** Matplotlib, Seaborn, Plotly
- **Dashboard:** Streamlit
- **Development:** Jupyter Notebook, VS Code
- **Version Control:** Git and GitHub

## 📊 Dataset Overview

The project uses the Zippto Night Owl assignment dataset, containing:

- Orders
- Customers
- Riders
- Stores
- Experiment assignments
- Hourly rider costs
- Business cost assumptions

The raw orders dataset initially contained **340,249 rows**.

### Data Cleaning Results

| Metric | Result |
|---|---:|
| Raw order rows | 340,249 |
| Duplicate order rows removed | 3,702 |
| Test orders excluded | 900 |
| Final cleaned records | 335,647 |
| Delivered orders | 316,981 |
| UTC-stamped raw timestamps | 102,224 |

Data preparation included duplicate removal, test-order exclusion, city-name normalization, timestamp standardization to IST, and refund reconciliation.

## 🌙 Business Definitions

- **Night orders:** Orders placed from 12:00 AM to before 4:00 AM IST.
- **Launch date:** September 28, 2026.
- **Analysis period:** Orders placed on or after the launch date.
- **On-time delivery:** Delivery completed within the promised delivery time.
- **Refund rate:** Refunded GMV divided by original GMV.

## 🔍 Key Business Analysis

The project answers 12 business questions:

1. Total delivered orders after cleaning.
2. Net GMV by city since launch.
3. Night order share.
4. Average order value: night vs day.
5. On-time delivery percentage: night vs day.
6. Contribution margin per order: night vs day.
7. City with the most negative night contribution per order.
8. Night customer repeat rate.
9. Refund rate: night vs day.
10. Duplicate order rows removed.
11. Raw rows with UTC timestamps.
12. Free-delivery experiment performance compared with the control group.

## 📈 Key Findings

| Business Metric | Result |
|---|---:|
| Total delivered orders | 316,981 |
| Night order share since launch | 16.89% |
| Day average order value | ₹575.30 |
| Night average order value | ₹475.08 |
| Day on-time delivery | 66.58% |
| Night on-time delivery