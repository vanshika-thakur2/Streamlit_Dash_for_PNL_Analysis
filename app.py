import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

st.set_page_config(
    page_title="Kittchen PNL Dashboard",
    page_icon="🍳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# kpi cards
st.markdown("""
<style>
.kpi-card {
    background-color: #1e2130;
    border-radius: 8px;
    padding: 16px 20px;
    border-left: 4px solid #6366f1;
    margin-bottom: 8px;
}
.kpi-label { color: #9ca3af; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; }
.kpi-value { color: #f9fafb; font-size: 1.5rem; font-weight: 700; margin: 4px 0; }
.kpi-sub   { color: #6b7280; font-size: 0.78rem; }
</style>
""", unsafe_allow_html=True)


# Data loading
@st.cache_data
def load_data():
    df = pd.read_excel("Kittchen_PNL_Data.xlsx", header=1)
    df.columns = df.columns.str.strip()

    df["GM_PCT"]       = (df["GROSS MARGIN"] / df["NET REVENUE"] * 100).round(2)
    df["CM"]           = df["GROSS MARGIN"]   
    df["CM_PCT"]       = df["GM_PCT"]
    df["EBITDA"]       = df["KITCHEN EBITDA"]
    df["EBITDA_PCT"]   = (df["EBITDA"] / df["NET REVENUE"] * 100).round(2)
    df["VARIANCE_PCT"] = (df["VARIANCE"] / df["NET REVENUE"] * 100).round(4)  

    month_order = ["Oct-2023", "Nov-2023", "Dec-2023", "Jan-2024", "Feb-2024", "Mar-2024"]
    df["MONTH"] = pd.Categorical(df["MONTH"], categories=month_order, ordered=True)
    df = df.sort_values("MONTH")
    return df

df = load_data()
MONTH_ORDER    = list(df["MONTH"].cat.categories)
ALL_CITIES     = sorted(df["CITY"].unique())
ALL_ZONES      = sorted(df["ZONE MAPPING"].unique())
ALL_STATUSES   = sorted(df["STATUS"].unique())
REV_COHORTS    = sorted(df["REVENUE COHORT"].unique())
CM_COHORTS     = sorted(df["CM COHORT"].unique())
EBITDA_CATS    = sorted(df["EBITDA CATEGORY"].unique())
EBITDA_COHORTS = sorted(df["EBITDA COHORT"].unique())

VARIANCE_BUCKETS = {
    "0% – 0.25%":   (0.00, 0.25),
    "0.25% – 0.5%": (0.25, 0.50),
    "0.5% – 0.75%": (0.50, 0.75),
    "0.75% – 1%":   (0.75, 1.00),
    "> 1%":         (1.00, 999),
}

REV_RANGES = {
    "< 20 Lacs":        (0,         2_000_000),
    "20 – 30 Lacs":     (2_000_000, 3_000_000),
    "30 – 40 Lacs":     (3_000_000, 4_000_000),
    "More than 40 Lacs":(4_000_000, 1e12),
}


# Sidebar
with st.sidebar:
    st.title("🍳 Kittchen PNL")
    st.caption("Analytics Suite")
    st.divider()

    dashboard = st.radio("Select Dashboard", ["Kitchen Level PNL", "Variance PNL"])
    st.divider()

    st.markdown("**Global Filters**")
    sel_months = st.multiselect("Month",  MONTH_ORDER,  default=MONTH_ORDER)
    sel_cities = st.multiselect("City",   ALL_CITIES,   default=ALL_CITIES)
    sel_zones  = st.multiselect("Zone",   ALL_ZONES,    default=ALL_ZONES)
    sel_status = st.multiselect("Status", ALL_STATUSES, default=ALL_STATUSES)

fdf = df[
    df["MONTH"].isin(sel_months) &
    df["CITY"].isin(sel_cities) &
    df["ZONE MAPPING"].isin(sel_zones) &
    df["STATUS"].isin(sel_status)
].copy()

def kpi_card(col, label, value, sub=""):
    col.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-sub">{sub}</div>
    </div>""", unsafe_allow_html=True)


#  DASHBOARD 1 : Kitchen Level PNL
if dashboard == "Kitchen Level PNL":

    st.header("Kitchen Level PNL")
    st.caption("Store-wise profitability breakdown across cities and months")

    with st.expander("Advanced Filters", expanded=False):
        c1, c2, c3, c4 = st.columns(4)
        sel_rev_cohort    = c1.multiselect("Revenue Cohort",  REV_COHORTS,    default=REV_COHORTS)
        sel_cm_cohort     = c2.multiselect("CM Cohort",       CM_COHORTS,     default=CM_COHORTS)
        sel_ebitda_cat    = c3.multiselect("EBITDA Category", EBITDA_CATS,    default=EBITDA_CATS)
        sel_ebitda_cohort = c4.multiselect("EBITDA Cohort",   EBITDA_COHORTS, default=EBITDA_COHORTS)

        c5, c6, c7 = st.columns(3)
        rev_range = c5.slider(
            "Net Revenue (₹)",
            float(fdf["NET REVENUE"].min()), float(fdf["NET REVENUE"].max()),
            (float(fdf["NET REVENUE"].min()), float(fdf["NET REVENUE"].max())),
            step=50000.0
        )
        cm_range = c6.slider(
            "CM Range (₹)",
            float(fdf["CM"].min()), float(fdf["CM"].max()),
            (float(fdf["CM"].min()), float(fdf["CM"].max())),
            step=50000.0
        )
        eb_range = c7.slider(
            "EBITDA Range (₹)",
            float(fdf["EBITDA"].min()), float(fdf["EBITDA"].max()),
            (float(fdf["EBITDA"].min()), float(fdf["EBITDA"].max())),
            step=50000.0
        )
    pdf = fdf[
        fdf["REVENUE COHORT"].isin(sel_rev_cohort) &
        fdf["CM COHORT"].isin(sel_cm_cohort) &
        fdf["EBITDA CATEGORY"].isin(sel_ebitda_cat) &
        fdf["EBITDA COHORT"].isin(sel_ebitda_cohort) &
        fdf["NET REVENUE"].between(*rev_range) &
        fdf["CM"].between(*cm_range) &
        fdf["EBITDA"].between(*eb_range)
    ]

    k1, k2, k3, k4, k5 = st.columns(5)
    kpi_card(k1, "Net Revenue",  f"₹{pdf['NET REVENUE'].sum()/1e7:.1f} Cr", f"{len(pdf):,} records")
    kpi_card(k2, "Gross Margin", f"₹{pdf['CM'].sum()/1e7:.1f} Cr",          f"Avg GM% {pdf['GM_PCT'].mean():.1f}%")
    kpi_card(k3, "EBITDA",       f"₹{pdf['EBITDA'].sum()/1e7:.1f} Cr",      f"Avg {pdf['EBITDA_PCT'].mean():.1f}%")
    kpi_card(k4, "Stores",       str(pdf["STORE"].nunique()),                f"{pdf['CITY'].nunique()} cities")
    kpi_card(k5, "Avg GM%",      f"{pdf['GM_PCT'].mean():.1f}%",            "Per kitchen")

    st.divider()

    st.subheader("Revenue & Margin Trends")

    col_left, col_right = st.columns([3, 2])

    with col_left:
        trend = (
            pdf.groupby("MONTH", observed=True)
            .agg(NET_REV=("NET REVENUE","sum"), CM=("CM","sum"), EBITDA=("EBITDA","sum"))
            .reset_index()
        )
        trend["MONTH"] = trend["MONTH"].astype(str)

        fig = go.Figure()
        fig.add_bar(x=trend["MONTH"], y=trend["NET_REV"]/1e5, name="Net Revenue", marker_color="#6366f1")
        fig.add_bar(x=trend["MONTH"], y=trend["CM"]/1e5,      name="Gross Margin",marker_color="#10b981")
        fig.add_bar(x=trend["MONTH"], y=trend["EBITDA"]/1e5,  name="EBITDA",      marker_color="#f59e0b")
        fig.update_layout(
            barmode="group", template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            yaxis_title="₹ Lakhs", legend=dict(orientation="h", y=1.1),
            margin=dict(l=0, r=0, t=10, b=0), height=320
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_right:
        city_rev = (
            pdf.groupby("CITY")["NET REVENUE"].sum()
            .reset_index()
            .sort_values("NET REVENUE")
        )
        fig2 = px.bar(
            city_rev, x="NET REVENUE", y="CITY", orientation="h",
            title="Revenue by City", template="plotly_dark",
            color="NET REVENUE", color_continuous_scale="Viridis"
        )
        fig2.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=40, b=0), height=320,
            coloraxis_showscale=False, xaxis_title="₹"
        )
        st.plotly_chart(fig2, use_container_width=True)

    st.divider()

    st.subheader("Margin Analysis")

    col_left2, col_right2 = st.columns([2, 3])

    with col_left2:
        cohort_margins = (
            pdf.groupby("REVENUE COHORT")
            .agg(Avg_GM=("GM_PCT","mean"), Avg_EBITDA=("EBITDA_PCT","mean"))
            .reset_index()
        )
        fig3 = go.Figure()
        fig3.add_bar(x=cohort_margins["REVENUE COHORT"], y=cohort_margins["Avg_GM"],
                     name="Avg GM%", marker_color="#6366f1")
        fig3.add_bar(x=cohort_margins["REVENUE COHORT"], y=cohort_margins["Avg_EBITDA"],
                     name="Avg EBITDA%", marker_color="#10b981")
        fig3.update_layout(
            barmode="group", template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            yaxis_title="%", legend=dict(orientation="h", y=1.1),
            margin=dict(l=0, r=0, t=30, b=0), height=300,
            title="Avg Margin % by Revenue Cohort"
        )
        st.plotly_chart(fig3, use_container_width=True)

    with col_right2:
        heatmap_data = (
            pdf.groupby(["CITY","MONTH"], observed=True)["GM_PCT"]
            .mean()
            .reset_index()
        )
        heatmap_data["MONTH"] = heatmap_data["MONTH"].astype(str)
        pivot = heatmap_data.pivot(index="CITY", columns="MONTH", values="GM_PCT")

        fig4 = go.Figure(go.Heatmap(
            z=pivot.values, x=list(pivot.columns), y=list(pivot.index),
            colorscale="RdYlGn", text=np.round(pivot.values, 1),
            texttemplate="%{text}%"
        ))
        fig4.update_layout(
            template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=25, b=0), height=300,
            title="GM% Heatmap : City × Month"
        )
        st.plotly_chart(fig4, use_container_width=True)

    st.divider()

    st.subheader("Store-Level Insights")

    col_a, col_b, col_c = st.columns([1.2, 1.2, 1.6])

    with col_a:
        ebitda_cat = pdf["EBITDA CATEGORY"].value_counts().reset_index()
        fig5 = px.pie(ebitda_cat, names="EBITDA CATEGORY", values="count",
                      hole=0.5, title="EBITDA Category",
                      color_discrete_sequence=["#10b981","#ef4444"])
        fig5.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                           margin=dict(l=0, r=0, t=40, b=0), height=280, showlegend=False)
        st.plotly_chart(fig5, use_container_width=True)

    with col_b:
        ebitda_coh = pdf["EBITDA COHORT"].value_counts().reset_index()
        fig6 = px.pie(ebitda_coh, names="EBITDA COHORT", values="count",
                      hole=0.5, title="EBITDA Cohort",
                      color_discrete_sequence=["#6366f1","#8b5cf6","#a78bfa"])
        fig6.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                           margin=dict(l=0, r=0, t=40, b=0), height=280, showlegend=False)
        st.plotly_chart(fig6, use_container_width=True)

    with col_c:
        top10 = (
            pdf.groupby("STORE")
            .agg(Revenue=("NET REVENUE","sum"), EBITDA=("EBITDA","sum"))
            .reset_index()
            .sort_values("Revenue", ascending=False)
            .head(10)
        )
        fig7 = go.Figure()
        fig7.add_bar(x=top10["Revenue"]/1e5, y=top10["STORE"], orientation="h",
                     name="Revenue", marker_color="#6366f1", opacity=0.85)
        fig7.add_bar(x=top10["EBITDA"]/1e5,  y=top10["STORE"], orientation="h",
                     name="EBITDA",  marker_color="#10b981", opacity=0.85)
        fig7.update_layout(
            barmode="overlay", template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            xaxis_title="₹ Lakhs", yaxis=dict(autorange="reversed"),
            legend=dict(orientation="h", y=1.1),
            margin=dict(l=0, r=0, t=10, b=0), height=280, title="Top 10 Stores"
        )
        st.plotly_chart(fig7, use_container_width=True)

    with st.expander("Detailed Store Data", expanded=False):
        show_cols = ["MONTH","CITY","STORE","STATUS","NET REVENUE","CM","EBITDA",
                     "GM_PCT","EBITDA_PCT","REVENUE COHORT","CM COHORT","EBITDA CATEGORY","EBITDA COHORT"]
        st.dataframe(pdf[show_cols].reset_index(drop=True), use_container_width=True, height=350)


#  DASHBOARD 2 : Variance PNL
else:
    st.header("Variance (Wastage) PNL")
    st.caption("Food material wastage : variance as % of net revenue")
    st.markdown("**Select Variance Bucket(s)**")
    bucket_cols = st.columns(len(VARIANCE_BUCKETS))
    selected_buckets = []
    for i, (label, _) in enumerate(VARIANCE_BUCKETS.items()):
        if bucket_cols[i].checkbox(label, value=True, key=f"vb_{i}"):
            selected_buckets.append(label)

    def get_bucket(pct):
        for name, (lo, hi) in VARIANCE_BUCKETS.items():
            if lo <= pct < hi:
                return name
        return "> 1%"

    vdf = fdf.copy()
    vdf["VAR_BUCKET"] = vdf["VARIANCE_PCT"].apply(get_bucket)
    vdf = vdf[vdf["VAR_BUCKET"].isin(selected_buckets)]

    def get_rev_range(r):
        for label, (lo, hi) in REV_RANGES.items():
            if lo <= r < hi:
                return label
        return "More than 40 Lacs"

    vdf["REV_RANGE"] = vdf["NET REVENUE"].apply(get_rev_range)

    k1, k2, k3, k4, k5 = st.columns(5)
    worst_city = vdf.groupby("CITY")["VARIANCE_PCT"].mean().idxmax() if not vdf.empty else "-"
    kpi_card(k1, "Avg Variance %",    f"{vdf['VARIANCE_PCT'].mean():.3f}%", "of Net Revenue")
    kpi_card(k2, "Total Wastage",     f"₹{vdf['VARIANCE'].sum()/1e5:.1f}L", f"{len(vdf):,} records")
    kpi_card(k3, "Kitchens",          str(vdf["STORE"].nunique()),           "filtered stores")
    kpi_card(k4, "Avg Wastage/Store", f"₹{vdf['VARIANCE'].mean():,.0f}",    "per month avg")
    kpi_card(k5, "Highest City",      worst_city,                            "by avg variance%")

    st.divider()

    sub1, sub2 = st.tabs([
        "Sub-Dashboard 1: Avg Variance % by Revenue Category",
        "Sub-Dashboard 2: Store Count by Month & Revenue Range"
    ])

    with sub1:
        st.subheader("Average Variance % by Revenue Category")

        if vdf.empty:
            st.warning("No data for selected filters.")
        else:
            col_left, col_right = st.columns([2, 1])

            rev_var = (
                vdf.groupby("REVENUE COHORT")
                .agg(Avg_Var_Pct=("VARIANCE_PCT","mean"), Count=("STORE","count"))
                .reset_index()
            )

            with col_left:
                fig = px.bar(
                    rev_var, x="REVENUE COHORT", y="Avg_Var_Pct",
                    text=rev_var["Avg_Var_Pct"].map(lambda v: f"{v:.3f}%"),
                    color="Avg_Var_Pct", color_continuous_scale="RdYlGn_r",
                    title="Avg Variance % per Revenue Cohort", template="plotly_dark"
                )
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    yaxis_title="Avg Variance %", coloraxis_showscale=False,
                    margin=dict(l=0, r=0, t=40, b=0), height=320
                )
                fig.update_traces(textposition="outside")
                st.plotly_chart(fig, use_container_width=True)

            with col_right:
                fig2 = px.pie(
                    rev_var, names="REVENUE COHORT", values="Count",
                    hole=0.5, title="Record Share by Cohort",
                    color_discrete_sequence=["#6366f1","#10b981","#f59e0b"]
                )
                fig2.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                                   margin=dict(l=0, r=0, t=40, b=0), height=320, showlegend=False)
                st.plotly_chart(fig2, use_container_width=True)

            st.subheader("Monthly Variance Trend by Revenue Cohort")
            monthly_var = (
                vdf.groupby(["MONTH","REVENUE COHORT"], observed=True)["VARIANCE_PCT"]
                .mean()
                .reset_index()
            )
            monthly_var["MONTH"] = monthly_var["MONTH"].astype(str)
            fig3 = px.line(
                monthly_var, x="MONTH", y="VARIANCE_PCT", color="REVENUE COHORT",
                markers=True, template="plotly_dark",
                color_discrete_sequence=["#6366f1","#10b981","#f59e0b"]
            )
            fig3.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                yaxis_title="Avg Variance %", legend=dict(orientation="h", y=1.1),
                margin=dict(l=0, r=0, t=40, b=0), height=300
            )
            st.plotly_chart(fig3, use_container_width=True)

            st.subheader("City × Revenue Cohort : Avg Variance %")
            city_var = (
                vdf.groupby(["CITY","REVENUE COHORT"], observed=True)["VARIANCE_PCT"]
                .mean()
                .reset_index()
            )
            pivot_cv = city_var.pivot(index="CITY", columns="REVENUE COHORT", values="VARIANCE_PCT").fillna(0)
            fig4 = go.Figure(go.Heatmap(
                z=pivot_cv.values, x=list(pivot_cv.columns), y=list(pivot_cv.index),
                colorscale="YlOrRd", text=np.round(pivot_cv.values, 3),
                texttemplate="%{text}%"
            ))
            fig4.update_layout(
                template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=0, r=0, t=10, b=0), height=260
            )
            st.plotly_chart(fig4, use_container_width=True)

    with sub2:
        st.subheader("Store Count: Revenue Range × Month")
        st.caption("Number of kitchen stores per revenue band per month, filtered by variance bucket")

        if vdf.empty:
            st.warning("No data for selected filters.")
        else:
            rev_order = list(REV_RANGES.keys())
            vdf["REV_RANGE"] = pd.Categorical(vdf["REV_RANGE"], categories=rev_order, ordered=True)

            pivot_tbl = (
                vdf.groupby(["REV_RANGE","MONTH"], observed=True)["STORE"]
                .count()
                .reset_index()
            )
            pivot_tbl.columns = ["Revenue Range", "Month", "Store Count"]
            pivot_tbl["Month"] = pivot_tbl["Month"].astype(str)

            pivot_wide = (
                pivot_tbl
                .pivot(index="Revenue Range", columns="Month", values="Store Count")
                .fillna(0)
                .astype(int)
            )
            pivot_wide["TOTAL"] = pivot_wide.sum(axis=1)
            pivot_wide.loc["TOTAL"] = pivot_wide.sum()

            display_months = [m for m in MONTH_ORDER if m in pivot_wide.columns]
            all_cols       = display_months + ["TOTAL"]
            pivot_display  = pivot_wide[all_cols]

            max_val = pivot_wide[display_months].max().max()

            fig_tbl = go.Figure(go.Table(
                header=dict(
                    values=[f"<b>{h}</b>" for h in ["Revenue Range"] + all_cols],
                    fill_color="#1e2130", font=dict(color="#9ca3af", size=12),
                    align="center", height=36
                ),
                cells=dict(
                    values=[list(pivot_display.index)] + [list(pivot_display[c]) for c in all_cols],
                    fill_color=(
                        [["#12141f"] * len(pivot_display.index)] +
                        [
                            [
                                "rgba(99,102,241,{:.2f})".format(min(v / max(max_val, 1), 0.85))
                                if isinstance(v, (int, np.integer)) and v > 0 else "#12141f"
                                for v in pivot_display[c]
                            ]
                            for c in all_cols
                        ]
                    ),
                    font=dict(color="#e5e7eb", size=12),
                    align="center", height=34
                )
            ))
            fig_tbl.update_layout(
                template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=0, r=0, t=0, b=0), height=280
            )
            st.plotly_chart(fig_tbl, use_container_width=True)

            st.subheader("Store Count by Revenue Range (Monthly)")
            fig5 = px.bar(
                pivot_tbl, x="Month", y="Store Count", color="Revenue Range",
                barmode="stack", template="plotly_dark",
                color_discrete_sequence=["#6366f1","#10b981","#f59e0b","#ef4444"]
            )
            fig5.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                legend=dict(orientation="h", y=1.05),
                margin=dict(l=0, r=0, t=40, b=0), height=320
            )
            st.plotly_chart(fig5, use_container_width=True)

            st.subheader("Store Distribution by Variance Bucket")
            bucket_grp = (
                vdf.groupby(["VAR_BUCKET","MONTH"], observed=True)["STORE"]
                .count()
                .reset_index()
            )
            bucket_grp["MONTH"] = bucket_grp["MONTH"].astype(str)
            fig6 = px.bar(
                bucket_grp, x="MONTH", y="STORE", color="VAR_BUCKET",
                barmode="group", template="plotly_dark",
                color_discrete_sequence=["#10b981","#6366f1","#f59e0b","#ef4444","#8b5cf6"],
                labels={"STORE": "Store Count", "VAR_BUCKET": "Variance Bucket"}
            )
            fig6.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                legend=dict(orientation="h", y=1.1),
                margin=dict(l=0, r=0, t=40, b=0), height=320
            )
            st.plotly_chart(fig6, use_container_width=True)