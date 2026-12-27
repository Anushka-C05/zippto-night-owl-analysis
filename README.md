# zippto-night-owl-analysis
Night Owl Delivery Analytics Dashboard using Python and Streamlit.

### Are late-night orders making or losing money?

An end-to-end data analytics project evaluating Zippto's late-night delivery performance, profitability, customer behaviour, and free-delivery experiment across four cities.

## Project Overview

This project analyzes order-level and operational data to understand whether late-night delivery is financially sustainable. It combines data cleaning, contribution-margin analysis, experiment evaluation, forecasting, and an interactive Streamlit dashboard.

## Key Findings

| Metric | Finding |
|---|---:|
| Delivered orders since launch | 316,981 |
| Night order share | 16.89% |
| Night average order value | ₹475.08 |
| Day average order value | ₹575.30 |
| Night contribution margin per order | -₹22.78 |
| Day contribution margin per order | ₹97.17 |
| Night repeat rate | 85.72% |
| Night on-time delivery rate | 80.31% |
| Day on-time delivery rate | 66.58% |
| Lowest Night contribution margin city | Hyderabad (-₹53.96/order) |

**Main takeaway:** Night orders generate demand and repeat usage, but the average Night order is loss-making after the included operating and store costs.

## Free-Delivery Experiment

The experiment compared a free-delivery group with a control group.

| Measure | Result |
|---|---:|
| Order-frequency lift | +14.85% |
| Conversion-rate difference | +0.35 percentage points (not significant) |
| AOV difference | -₹0.45 (not significant) |
| Contribution-margin impact per assigned user | -₹19.38 (significantly worse) |

Free delivery increased order frequency, but contribution margin per assigned user was significantly worse. The results do not support rolling out free delivery solely to increase order frequency.

## Optional Analyses

1. **Day-of-week analysis:** Compares order volumes across weekdays and weekends.
2. **Four-week demand forecast:** Compares forecasting approaches using historical weekly Night orders.
3. **Ask-Data Chat:** Provides a question-and-answer interface for selected project metrics using predefined calculations and question-routing logic. It is not presented as a generative AI chatbot.

## Interactive Dashboard

[Open Zippto Night Owl Dashboard](https://zippto-night-owl-analysis-elm3nsbzlaxvk3tvblxqsi.streamlit.app/)

Dashboard features:
- KPI overview
- Day vs Night comparisons
- City-wise contribution-margin analysis
- Experiment results and statistical significance
- Weekly experiment trends
- Interactive filters
- Ask-Data Chat interface

## Methodology

### 1. Data Quality
- Identified and removed duplicate records.
- Standardized city values.
- Handled timestamp and timezone inconsistencies.
- Reviewed refunds, negative values, and test orders.
- Documented cleaning decisions and their impact.

### 2. Contribution Margin
The analysis moves from GMV to net revenue and deducts relevant operating costs, including rider, packaging, and allocated Night store costs.

Night store-cost allocation accounts for enabled store-nights, including store-nights with no orders.

### 3. Experiment Evaluation
The free-delivery experiment is evaluated using conversion, order frequency, AOV, and contribution margin per assigned user. Statistical tests, confidence intervals, and randomization balance checks are included.

### 4. Forecasting
Historical weekly Night orders are used to compare forecasting methods. Model selection and forecast assumptions are documented in the notebook.

## Technology Stack

- Python
- Pandas and NumPy
- SQL / MySQL
- Jupyter Notebook / Google Colab
- Streamlit
- Plotly
- Statistical testing and forecasting
- Git and GitHub

## Run Locally

Clone the repository:

```bash
git clone https://github.com/Anushka-C05/zippto-night-owl-analysis.git
cd zippto-night-owl-analysis
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the dashboard:

```bash
streamlit run streamlit_app.py
```

## Project Deliverables

- Analysis notebook containing data cleaning, business analysis, experiment evaluation, and optional tasks.
- Interactive Streamlit dashboard.
- Business report with findings, recommendations, and CFO memo.
- Ask-Data Chat interface.

## Author

**Anushka Chaudhari**

GitHub: https://github.com/Anushka-C05

---

*Completed as part of the AccioJob Data Analyst (Gen AI) Build assignment.*
