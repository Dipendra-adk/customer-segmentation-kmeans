import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import streamlit as st
from scipy import stats
from scipy.stats import pearsonr
from sklearn.preprocessing import MinMaxScaler


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(PROJECT_ROOT)


st.set_page_config(
    page_title            = "Customer Segmentation Dashboard",
    page_icon             = "🛡️",
    layout                = "wide",
    initial_sidebar_state = "expanded",
)


PALETTE  = ["#7F77DD", "#1D9E75", "#EF9F27", "#E24B4A", "#378ADD"]
SEGMENTS = ["Segment1", "Segment2", "Segment3", "Segment4", "Segment5"]


BUSINESS_LABELS = {
    "Segment1": "High Earner · Low Premium",     
    "Segment2": "Mid-Range Customers",             
    "Segment3": "Highest Income Segment",       
    "Segment4": "Budget-Conscious",               
    "Segment5": "Highest Premium Payers",    
}

#  Data-honest recommendations
RECOMMENDATIONS = {
    "Segment1": (
        "RETAIN + UPSELL PREMIUM",
        "Income rank 4/5 (₹82,912 avg) but pays LOWEST premium (rank 1/5, ₹2,966 avg). "
        "Gap between earning power and current spend = upsell opportunity. "
        "Revenue contribution: 15.9% — smaller than size (16.2%) due to low premium. "
        "Priority: increase premium attachment without losing these customers."
    ),
    "Segment2": (
        "CROSS-SELL",
        "Mid income (rank 2/5, ₹82,432) and mid premium (rank 3/5, ₹3,014). "
        "Most balanced segment — stable base. "
        "Revenue contribution: 21.3% matches size (21.4%). "
        "Cross-sell additional coverage products to increase revenue per customer."
    ),
    "Segment3": (
        "CONVERT TO HIGHER PREMIUM",
        "HIGHEST income segment (rank 5/5, ₹84,583) but only 2nd lowest premium (₹2,996). "
        "Largest untapped potential in the portfolio — income supports higher premium. "
        "Revenue contribution: 17.2% below size (17.3%). "
        "Priority: present higher-coverage products that match their income level."
    ),
    "Segment4": (
        "PROTECT — CHURN RISK",
        "LOWEST income segment (rank 1/5, ₹81,679) but pays 4th highest premium (₹3,058). "
        "Premium-to-income ratio is worst in portfolio — most price-sensitive group. "
        "Revenue contribution: 19.1%. "
        "Avoid premium increases. Focus on retention and value messaging."
    ),
    "Segment5": (
        "MAXIMISE RETENTION",
        "Highest premium payers (rank 5/5, ₹3,061). Largest segment (13,976 customers, 26.1%). "
        "Drives 26.4% of total revenue — the single most important group. "
        "Revenue lead over size (26.4% vs 26.1%) is driven by volume + highest premium. "
        "Any churn here has outsized impact. Invest heavily in retention."
    ),
}

# HELPER: Cramér's V ────
def cramers_v(col1, col2, dataframe):
    ct   = pd.crosstab(dataframe[col1], dataframe[col2])
    chi2 = stats.chi2_contingency(ct)[0]
    n    = ct.sum().sum()
    return np.sqrt(chi2 / (n * (min(ct.shape) - 1)))

def v_label(v):
    if v < 0.10: return "negligible"
    if v < 0.20: return "small"
    if v < 0.40: return "moderate"
    return "strong"

# DATA LOADER 
@st.cache_data
def load_data() -> pd.DataFrame:
    for path in [
        "data/processed/customer_segmentation_LABELLED.csv",
        "data/processed/customer_segmentation_CLEAN.csv",
    ]:
        if os.path.exists(path):
            df = pd.read_csv(path)
            df["Purchase History"] = pd.to_datetime(df["Purchase History"])
            df["purchase_year"]    = df["Purchase History"].dt.year
            df["purchase_month"]   = df["Purchase History"].dt.month
            if "Business Label" not in df.columns:
                df["Business Label"] = df["Segmentation Group"].map(BUSINESS_LABELS)
            return df
    st.error(" Data not found. Run Phase 2 — Data Cleaning notebook first.")
    st.stop()


df_full = load_data()


with st.sidebar:
    st.markdown("## Segmentation")
    st.markdown("**Insurance Customer Analytics**")
    st.markdown("---")

    selected = st.selectbox(
        "🔍 Filter by Segment",
        ["All Segments"] + sorted(df_full["Segmentation Group"].unique().tolist())
    )
    st.markdown("---")
    page = st.radio("Navigate to", [
        "Executive Overview",
        "Demographics",
        "Financial Analysis",
        "Product & Preferences",
        "Geography & Time",
        "Segment Profiles",
    ])
    st.markdown("---")
    st.caption(f"Dataset: {len(df_full):,} customers")
    st.caption("Segments differ by <2% on all features")

df       = df_full if selected == "All Segments" else df_full[df_full["Segmentation Group"] == selected]
seg_order = sorted(df_full["Segmentation Group"].unique())

def show(fig):
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


# PAGE 1 — EXECUTIVE OVERVIEW

if page == "Executive Overview":
    st.title("Executive Overview")
    st.caption(f"Showing: **{selected}**  |  {len(df):,} customers")

    # Honest data quality note
    st.info(
        "**Analyst Note:** All 5 segments have nearly identical profiles "
        "(income CV=1.3%, premium CV=1.4%). Revenue differences below are driven by "
        "**customer count**, not behaviour or income level."
    )
    st.markdown("---")

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Customers",    f"{len(df):,}")
    c2.metric("Avg Premium",        f"₹{df['Premium Amount'].mean():,.0f}")
    c3.metric("Avg Income",         f"₹{df['Income Level'].mean():,.0f}")
    c4.metric("Avg Coverage",       f"₹{df['Coverage Amount'].mean()/1e5:.1f}L")
    c5.metric("Avg Age",            f"{df['Age'].mean():.1f} yrs")

    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        seg_cnt = df_full["Segmentation Group"].value_counts().sort_index()
        fig, ax = plt.subplots(figsize=(6, 5))
        _, _, autotexts = ax.pie(
            seg_cnt.values, labels=seg_cnt.index, colors=PALETTE,
            autopct="%1.1f%%", startangle=90, pctdistance=0.82,
            wedgeprops={"linewidth": 2.5, "edgecolor": "white"}
        )
        for at in autotexts: at.set_fontsize(9)
        ax.add_artist(plt.Circle((0, 0), 0.60, fc="white"))
        ax.text(0, 0, f"{len(df_full):,}\nCustomers", ha="center", va="center",
                fontsize=11, fontweight="bold", color="#333")
        ax.set_title("Segment Distribution", fontweight="bold", fontsize=12)
        show(fig)

    with col2:
        seg_prem = df_full.groupby("Segmentation Group")["Premium Amount"].mean().sort_index()
        fig, ax  = plt.subplots(figsize=(6, 5))
        bars = ax.bar(seg_prem.index, seg_prem.values,
                      color=PALETTE, edgecolor="white", linewidth=1.5)
        ax.set_title(
            "Avg Premium per Segment\n"
            f"Range: ₹{seg_prem.min():,.0f}–₹{seg_prem.max():,.0f} "
            f"(only ₹{seg_prem.max()-seg_prem.min():.0f} difference)",
            fontweight="bold", fontsize=10
        )
        ax.set_ylabel("Avg Premium (₹)")
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:,.0f}"))
        for bar, v in zip(bars, seg_prem.values):
            ax.text(bar.get_x() + bar.get_width()/2, v + 10,
                    f"₹{v:,.0f}", ha="center", fontsize=8, fontweight="bold")
        plt.tight_layout()
        show(fig)

    st.markdown("---")
    st.subheader("Revenue Contribution per Segment")
    rev = df_full.groupby("Segmentation Group").agg(
        Customers     = ("Customer ID",    "count"),
        Total_Premium = ("Premium Amount", "sum"),
        Avg_Premium   = ("Premium Amount", "mean"),
        Avg_Income    = ("Income Level",   "mean"),
    ).round(0)
    rev["Revenue_Share_%"] = (rev["Total_Premium"] / rev["Total_Premium"].sum() * 100).round(1)
    rev["Business_Label"]  = rev.index.map(BUSINESS_LABELS)
    st.dataframe(
        rev[["Business_Label","Customers","Total_Premium","Avg_Premium","Avg_Income","Revenue_Share_%"]],
        use_container_width=True
    )
    st.caption("Revenue differences are proportional to customer count — avg premium barely varies (₹95 range)")



# PAGE 2 — DEMOGRAPHICS

elif page == "Demographics":
    st.title("Demographics")
    st.caption(f"Showing: **{selected}**  |  {len(df):,} customers")
    st.info("All demographic features show Cramér's V < 0.03 — segments are demographically indistinct.")
    st.markdown("---")

    col1, col2 = st.columns(2)
    with col1:
        fig, ax = plt.subplots(figsize=(7, 4))
        sns.boxplot(data=df_full, x="Segmentation Group", y="Age",
                    order=seg_order, palette=PALETTE, ax=ax)
        age_means = df_full.groupby("Segmentation Group")["Age"].mean()
        ax.set_title(
            f"Age Distribution by Segment\n"
            f"Range: {age_means.min():.1f}–{age_means.max():.1f} yrs avg (CV=1.2%)",
            fontweight="bold", fontsize=10
        )
        ax.set_xlabel("")
        plt.tight_layout()
        show(fig)

    with col2:
        g_ct = pd.crosstab(df_full["Segmentation Group"], df_full["Gender"],
                           normalize="index") * 100
        v_g  = cramers_v("Segmentation Group", "Gender", df_full)
        fig, ax = plt.subplots(figsize=(7, 4))
        g_ct.loc[seg_order].plot(kind="bar", stacked=True, ax=ax,
                                  color=["#E24B4A","#378ADD"], edgecolor="white", width=0.6)
        ax.set_title(f"Gender Split per Segment (%)\nCramér's V={v_g:.3f} ({v_label(v_g)})",
                     fontweight="bold", fontsize=10)
        ax.set_xlabel("")
        ax.set_ylabel("% of Segment")
        ax.tick_params(axis="x", rotation=0)
        ax.legend(title="Gender")
        plt.tight_layout()
        show(fig)

    st.markdown("---")
    v_edu = cramers_v("Segmentation Group", "Education Level", df_full)
    edu_ct = pd.crosstab(df_full["Segmentation Group"], df_full["Education Level"],
                         normalize="index") * 100
    edu_order_list = ["High School Diploma","Associate Degree","Bachelor'S Degree","Master'S Degree","Doctorate"]
    edu_cols = [e for e in edu_order_list if e in edu_ct.columns]
    edu_ct   = edu_ct.reindex(columns=edu_cols)
    fig, ax  = plt.subplots(figsize=(13, 4))
    edu_ct.loc[seg_order].plot(kind="bar", ax=ax, edgecolor="white", width=0.65)
    ax.set_title(f"Education Level per Segment (%)\nCramér's V={v_edu:.3f} ({v_label(v_edu)})",
                 fontweight="bold", fontsize=10)
    ax.set_xlabel("")
    ax.set_ylabel("% of Segment")
    ax.tick_params(axis="x", rotation=0)
    ax.legend(title="Education", bbox_to_anchor=(1.01, 1), fontsize=8)
    plt.tight_layout()
    show(fig)

    v_mar = cramers_v("Segmentation Group", "Marital Status", df_full)
    marital_ct = pd.crosstab(df_full["Segmentation Group"], df_full["Marital Status"],
                              normalize="index") * 100
    fig, ax = plt.subplots(figsize=(13, 4))
    marital_ct.loc[seg_order].plot(kind="bar", stacked=True, ax=ax, edgecolor="white", width=0.65)
    ax.set_title(f"Marital Status per Segment (%)\nCramér's V={v_mar:.3f} ({v_label(v_mar)})",
                 fontweight="bold", fontsize=10)
    ax.set_xlabel("")
    ax.tick_params(axis="x", rotation=0)
    ax.legend(title="Marital Status", bbox_to_anchor=(1.01, 1), fontsize=8)
    plt.tight_layout()
    show(fig)


# PAGE 3 — FINANCIAL ANALYSIS

elif page == "Financial Analysis":
    st.title("Financial Analysis")
    st.caption(f"Showing: **{selected}**  |  {len(df):,} customers")
    st.markdown("---")

    col1, col2 = st.columns(2)
    inc_means = df_full.groupby("Segmentation Group")["Income Level"].mean()
    prem_means = df_full.groupby("Segmentation Group")["Premium Amount"].mean()

    with col1:
        fig, ax = plt.subplots(figsize=(7, 4))
        sns.boxplot(data=df_full, x="Segmentation Group", y="Income Level",
                    order=seg_order, palette=PALETTE, ax=ax)
        ax.set_title(
            f"Income Level by Segment\n"
            f"Avg range: ₹{inc_means.min():,.0f}–₹{inc_means.max():,.0f} (CV=1.3%)",
            fontweight="bold", fontsize=10
        )
        ax.set_xlabel("")
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1000:.0f}k"))
        plt.tight_layout()
        show(fig)

    with col2:
        fig, ax = plt.subplots(figsize=(7, 4))
        sns.boxplot(data=df_full, x="Segmentation Group", y="Premium Amount",
                    order=seg_order, palette=PALETTE, ax=ax)
        ax.set_title(
            f"Premium Amount by Segment\n"
            f"Avg range: ₹{prem_means.min():,.0f}–₹{prem_means.max():,.0f} (CV=1.4%)",
            fontweight="bold", fontsize=10
        )
        ax.set_xlabel("")
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1000:.0f}k"))
        plt.tight_layout()
        show(fig)

    st.markdown("---")
    st.subheader("Income vs Premium Scatter")

    # Added correlation annotation 
    r_val, p_val = pearsonr(df_full["Income Level"], df_full["Premium Amount"])
    fig, ax = plt.subplots(figsize=(13, 5))
    for i, seg in enumerate(seg_order):
        sub = df_full[df_full["Segmentation Group"] == seg].sample(
            min(1500, (df_full["Segmentation Group"] == seg).sum()), random_state=42)
        ax.scatter(sub["Income Level"], sub["Premium Amount"],
                   color=PALETTE[i], alpha=0.35, s=10, label=seg)
    ax.text(
        0.03, 0.97,
        f"Pearson r = {r_val:.3f}   (p = {p_val:.2f})\n"
        f"→ No relationship between income and premium.\n"
        f"   A customer's income does NOT predict their premium.",
        transform=ax.transAxes, fontsize=9, verticalalignment="top",
        bbox=dict(boxstyle="round", facecolor="white", alpha=0.9, edgecolor="#ccc")
    )
    ax.set_xlabel("Income Level (₹)")
    ax.set_ylabel("Premium Amount (₹)")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x/1000:.0f}k"))
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1000:.0f}k"))
    ax.legend(markerscale=3, fontsize=8)
    ax.set_title("Income vs Premium — No Correlation (r ≈ 0)", fontweight="bold")
    plt.tight_layout()
    show(fig)

    st.markdown("---")
    st.subheader("Income Bracket Distribution")
    bins   = [0, 30000, 60000, 100000, float("inf")]
    labels = ["Low (<30k)", "Mid (30-60k)", "Upper-Mid (60-100k)", "High (100k+)"]
    df_tmp = df_full.copy()
    df_tmp["income_bracket"] = pd.cut(df_tmp["Income Level"], bins=bins, labels=labels)
    ib_ct = pd.crosstab(df_tmp["Segmentation Group"], df_tmp["income_bracket"],
                        normalize="index") * 100
    fig, ax = plt.subplots(figsize=(13, 4))
    ib_ct.loc[seg_order].plot(kind="bar", ax=ax,
                               color=["#E24B4A","#EF9F27","#1D9E75","#7F77DD"],
                               edgecolor="white", width=0.7)
    ax.set_title("Income Bracket Mix per Segment (%)\n"
                 "All segments: Low≈5%, Mid≈29%, Upper-Mid≈28%, High≈36% — nearly identical",
                 fontweight="bold", fontsize=10)
    ax.set_ylabel("% of Segment")
    ax.set_xlabel("")
    ax.tick_params(axis="x", rotation=0)
    ax.legend(title="Bracket", bbox_to_anchor=(1.01, 1), fontsize=8)
    plt.tight_layout()
    show(fig)


# PAGE 4 — PRODUCT & PREFERENCES

elif page == "Product & Preferences":
    st.title("Product & Preferences")
    st.caption(f"Showing: **{selected}**")
    st.info("All preference and product features have Cramér's V < 0.03 — segments share same preferences.")
    st.markdown("---")

    col1, col2 = st.columns(2)
    with col1:
        v_pol = cramers_v("Segmentation Group", "Policy Type", df_full)
        p_ct  = pd.crosstab(df_full["Segmentation Group"], df_full["Policy Type"],
                             normalize="index") * 100
        fig, ax = plt.subplots(figsize=(7, 4))
        p_ct.loc[seg_order].plot(kind="bar", ax=ax, color=PALETTE, edgecolor="white", width=0.65)
        ax.set_title(f"Policy Type per Segment (%)\nCramér's V={v_pol:.3f} — Group policy leads ALL segments",
                     fontweight="bold", fontsize=9)
        ax.set_xlabel("")
        ax.tick_params(axis="x", rotation=0)
        ax.legend(title="Policy", fontsize=8)
        plt.tight_layout()
        show(fig)

    with col2:
        cov_means = df_full.groupby("Segmentation Group")["Coverage Amount"].mean()
        fig, ax = plt.subplots(figsize=(7, 4))
        sns.boxplot(data=df_full, x="Segmentation Group", y="Coverage Amount",
                    order=seg_order, palette=PALETTE, ax=ax)
        ax.set_title(
            f"Coverage Amount by Segment\n"
            f"Median range: {cov_means.min()/1e5:.1f}L–{cov_means.max()/1e5:.1f}L avg (CV=1.5%)",
            fontweight="bold", fontsize=10
        )
        ax.set_xlabel("")
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1e5:.1f}L"))
        plt.tight_layout()
        show(fig)

    st.markdown("---")
    for col_name, base_title in [
        ("Preferred Communication Channel", "Communication Channel (%)"),
        ("Preferred Contact Time",          "Preferred Contact Time (%)"),
        ("Preferred Language",              "Preferred Language (%)"),
    ]:
        v = cramers_v("Segmentation Group", col_name, df_full)
        ct = pd.crosstab(df_full["Segmentation Group"], df_full[col_name],
                         normalize="index") * 100
        top_cats = ct.idxmax(axis=1)
        all_same = len(set(top_cats.values)) == 1
        same_note = f" — same top choice in ALL segments: {top_cats.iloc[0]}" if all_same else ""
        fig, ax = plt.subplots(figsize=(13, 3.5))
        ct.loc[seg_order].plot(kind="bar", ax=ax, edgecolor="white", width=0.65)
        ax.set_title(f"{base_title}\nCramér's V={v:.3f} ({v_label(v)}){same_note}",
                     fontweight="bold", fontsize=9)
        ax.set_xlabel("")
        ax.set_ylabel("% of Segment")
        ax.tick_params(axis="x", rotation=0)
        ax.legend(bbox_to_anchor=(1.01, 1), fontsize=8)
        plt.tight_layout()
        show(fig)



# PAGE 5 — GEOGRAPHY & TIME

elif page == "Geography & Time":
    st.title("Geography & Time")
    st.caption(f"Showing: **{selected}**")
    st.warning("Geographic data is synthetically generated — regional counts do not reflect real population distribution.")
    st.markdown("---")

    col1, col2 = st.columns([1.2, 1])
    with col1:
        top15 = df["Geographic Information"].value_counts().head(15).reset_index()
        top15.columns = ["Region", "Count"]
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.barh(top15["Region"][::-1], top15["Count"][::-1], color="#7F77DD", edgecolor="white")
        ax.set_title("Top 15 Regions by Customer Count\n(synthetic data — not real population proportions)",
                     fontweight="bold", fontsize=10)
        ax.set_xlabel("Customers")
        plt.tight_layout()
        show(fig)

    with col2:
        monthly = df.groupby("purchase_month").size().reset_index(name="count")
        month_labels = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
        fig, ax = plt.subplots(figsize=(6, 6))
        ax.bar(monthly["purchase_month"], monthly["count"], color="#1D9E75", edgecolor="white")
        ax.set_xticks(range(1, 13))
        ax.set_xticklabels(month_labels, rotation=45, ha="right", fontsize=8)
        ax.set_title("Purchases by Month", fontweight="bold")
        ax.set_ylabel("Customers")
        plt.tight_layout()
        show(fig)

    st.markdown("---")
    st.subheader("Annual Purchase Trend by Segment")
    yearly = df_full.groupby(["purchase_year","Segmentation Group"]).size().reset_index(name="count")
    fig, ax = plt.subplots(figsize=(13, 5))
    for i, seg in enumerate(seg_order):
        sub = yearly[yearly["Segmentation Group"] == seg]
        ax.plot(sub["purchase_year"], sub["count"],
                marker="o", color=PALETTE[i], label=seg, linewidth=2)
    ax.set_title("YoY Purchase Trend per Segment\nAll segments flat 2018–2023 — no meaningful growth or decline",
                 fontweight="bold", fontsize=10)
    ax.set_xlabel("Year")
    ax.set_ylabel("Customers")
    ax.legend()
    plt.tight_layout()
    show(fig)


# PAGE 6 — SEGMENT PROFILES

elif page == "Segment Profiles":
    st.title("Segment Profiles & Recommendations")
    st.info(
        "**Important:** All segments differ by less than 2% on every feature. "
        "Labels and recommendations below reflect RELATIVE rankings — not absolute differences."
    )
    st.markdown("---")

    NUM_COLS = ["Age","Income Level","Coverage Amount","Premium Amount"]
    profile  = df_full.groupby("Segmentation Group")[NUM_COLS].mean()
    cvs      = {col: (profile[col].std()/profile[col].mean()*100) for col in NUM_COLS}

    norm = pd.DataFrame(
        MinMaxScaler().fit_transform(profile),
        index=profile.index,
        columns=["Age","Income","Coverage","Premium"]
    )

    col1, col2 = st.columns(2)
    with col1:
        fig, ax = plt.subplots(figsize=(7, 4))
        norm.T.plot(kind="bar", ax=ax, color=PALETTE, edgecolor="white", width=0.7)
        ax.set_title(
            "Segment Profiles (normalised for scale only)\n"
            "Bars = RANK — actual differences are <2% on all features",
            fontweight="bold", fontsize=9
        )
        ax.set_ylabel("Normalised rank (0=lowest, 1=highest)")
        ax.set_xticklabels(["Age","Income","Coverage","Premium"], rotation=0)
        ax.legend(title="Segment", fontsize=8)
        plt.tight_layout()
        show(fig)

    with col2:
        # Added magnitude warning to heatmap 
        fig, ax = plt.subplots(figsize=(7, 4))
        sns.heatmap(norm, annot=profile.values.round(0), fmt=".0f",
                    cmap="YlOrRd", ax=ax, linewidths=0.5, annot_kws={"size": 9})
        ax.set_title(
            f"Heatmap — colour=RANK, numbers=raw\n"
            f"CV: Age={cvs['Age']:.1f}% | Income={cvs['Income Level']:.1f}% | "
            f"Coverage={cvs['Coverage Amount']:.1f}% | Premium={cvs['Premium Amount']:.1f}%",
            fontweight="bold", fontsize=8
        )
        ax.set_xticklabels(["Age","Income","Coverage","Premium"], rotation=15)
        plt.tight_layout()
        show(fig)

    st.markdown("---")
    st.subheader("Business Labels & Actions per Segment")
    st.caption("Labels reflect relative rank (1st/2nd/3rd best on a metric) — not absolute differences")

    for seg, (action, desc) in RECOMMENDATIONS.items():
        label = BUSINESS_LABELS[seg]
        row   = profile.loc[seg]
        with st.expander(f"{seg} — {label}  |  Action: **{action}**", expanded=False):
            ca, cb = st.columns([1, 3])
            with ca:
                inc_rank  = int(profile["Income Level"].rank()[seg])
                prem_rank = int(profile["Premium Amount"].rank()[seg])
                st.metric("Avg Income",   f"₹{row['Income Level']:,.0f}")
                st.metric("Income Rank",  f"{inc_rank}/5")
                st.metric("Avg Premium",  f"₹{row['Premium Amount']:,.0f}")
                st.metric("Premium Rank", f"{prem_rank}/5")
                st.metric("Avg Age",      f"{row['Age']:.1f} yrs")
            with cb:
                st.markdown(f"**Priority Action:** `{action}`")
                st.markdown(desc)

    st.markdown("---")
    csv = df_full.to_csv(index=False).encode("utf-8")
    st.download_button(
        label     = " Download Full Labelled Dataset (CSV)",
        data      = csv,
        file_name = "customer_segmentation_LABELLED.csv",
        mime      = "text/csv",
    )