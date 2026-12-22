from urllib.parse import quote_plus
import pandas as pd
from sqlalchemy import create_engine
from openpyxl.formatting.rule import ColorScaleRule

MYSQL_PASSWORD = "Dax@1109"  # <-- Same MySQL root password
OUTPUT_PATH = "excel/SaaS_Executive_Summary.xlsx"

engine = create_engine(
    f"mysql+mysqlconnector://root:{quote_plus(MYSQL_PASSWORD)}@localhost:3306/saas_analytics"
)

mrr_df = pd.read_sql("SELECT * FROM vw_monthly_mrr", engine)
nrr_df = pd.read_sql("SELECT * FROM vw_nrr_monthly", engine)
cohort_df = pd.read_sql("SELECT * FROM vw_cohort_retention", engine)
channel_df = pd.read_sql("SELECT * FROM vw_channel_ltv", engine)
engage_df = pd.read_sql("SELECT * FROM vw_onboarding_engagement", engine)
churn_df = pd.read_sql("SELECT * FROM vw_rolling_30d_churn", engine)

# Pivot cohort view into a month-by-month matrix
cohort_pivot = cohort_df.pivot(
    index="cohort_month", columns="month_number", values="retention_pct"
)
cohort_pivot.columns = [f"M{int(c)}" for c in cohort_pivot.columns]

# High-level KPI table
kpi_df = pd.DataFrame([
    {"Metric": "Latest Monthly MRR ($)", "Value": round(mrr_df["mrr"].iloc[-1], 2)},
    {"Metric": "Latest MoM MRR Growth (%)", "Value": round(mrr_df["mom_mrr_growth_pct"].iloc[-1], 2)},
    {"Metric": "Latest NRR (%)", "Value": round(nrr_df["nrr_pct"].iloc[-1], 2)},
    {"Metric": "Avg Rolling 30-Day Churn (%)", "Value": round(churn_df["rolling_30d_churn_pct"].mean(), 2)},
    {"Metric": "Highest LTV Channel", "Value": channel_df.iloc[0]["acquisition_channel"]},
    {"Metric": "Highest Channel LTV ($)", "Value": round(channel_df.iloc[0]["avg_ltv"], 2)},
    {"Metric": "Lowest LTV Channel", "Value": channel_df.iloc[-1]["acquisition_channel"]},
    {"Metric": "Lowest Channel LTV ($)", "Value": round(channel_df.iloc[-1]["avg_ltv"], 2)},
])

with pd.ExcelWriter(OUTPUT_PATH, engine="openpyxl") as writer:
    kpi_df.to_excel(writer, sheet_name="Executive_Summary", index=False)
    engage_df.to_excel(writer, sheet_name="Executive_Summary", index=False, startrow=11)
    cohort_pivot.to_excel(writer, sheet_name="Cohort_Heatmap")
    channel_df.to_excel(writer, sheet_name="Channel_LTV_Breakdown", index=False)
    mrr_df.to_excel(writer, sheet_name="MRR_Trend", index=False)
    nrr_df.to_excel(writer, sheet_name="NRR_Monthly", index=False)

    # Apply red-yellow-green heatmap color scale to Cohort_Heatmap
    ws = writer.sheets["Cohort_Heatmap"]
    max_row = ws.max_row
    max_col_letter = ws.cell(row=1, column=ws.max_column).column_letter
    ws.conditional_formatting.add(
        f"B2:{max_col_letter}{max_row}",
        ColorScaleRule(
            start_type="num", start_value=15, start_color="F8696B",
            mid_type="num", mid_value=50, mid_color="FFEB84",
            end_type="num", end_value=100, end_color="63BE7B",
        ),
    )

print(f"Saved {OUTPUT_PATH}")