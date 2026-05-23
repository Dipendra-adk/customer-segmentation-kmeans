import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import streamlit as st

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(PROJECT_ROOT)

# PAGE CONFIG 
st.set_page_config(
    page_title            = "Customer Segmentation Dashboard",
    page_icon             = "🛡️",
    layout                = "wide",
    initial_sidebar_state = "expanded",
)

# CONSTANTS 
PALETTE  = ["#7F77DD", "#1D9E75", "#EF9F27", "#E24B4A", "#378ADD"]
SEGMENTS = ["Segment1", "Segment2", "Segment3", "Segment4", "Segment5"]

BUSINESS_LABELS = {
    "Segment1": "💰 High-Value Earners",
    "Segment2": "👨‍👩‍👧 Family Protectors",
    "Segment3": "🌱 Young Starters",
    "Segment4": "🏢 Corporate Professionals",
    "Segment5": "🛡️ Risk-Averse Savers",
}

RECOMMENDATIONS = {
    "Segment1": ("RETAIN",           "Highest revenue customers. Offer exclusive coverage packages and loyalty rewards. "
                                     "Any churn is disproportionately costly — invest in 1:1 outreach."),
    "Segment2": ("CROSS-SELL",       "Family-oriented customers. Bundle family and spouse/child cover add-ons. "
                                     "Evening contact preferred. Lead with family security messaging."),
    "Segment3": ("ACQUIRE & GROW",   "Youngest segment with highest lifetime value potential. "
                                     "Digital-first onboarding, entry-level policies with clear upgrade paths."),
    "Segment4": ("UPSELL",           "High-income professionals. Push group/corporate policies via employer partnerships. "
                                     "Tax-benefit angle converts well. Formal email channel preferred."),
    "Segment5": ("RETAIN & REASSURE","Most price-sensitive segment. Avoid aggressive upsell. Lead with "
                                     "trust, stability, and claim settlement ratio. Use mail/phone channels."),
}

#  DATA LOADER 
@st.cache_data
def load_data() -> pd.DataFrame:
    """Load cleaned or labelled CSV. Cached so disk is read only once."""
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

    st.error(
        " No data file found.\n\n"
        "**Fix:** Run the **Phase 2 — Data Cleaning** notebook first, "
        "then relaunch this dashboard."
    )
    st.stop()


df_full = load_data()

#  SIDEBAR 
with st.sidebar:
    st.markdown("## 🛡️ Segmentation")
    st.markdown("**Insurance Customer Analytics**")
    st.markdown("---")

    selected = st.selectbox(
        "🔍 Filter by Segment",
        ["All Segments"] + sorted(df_full["Segmentation Group"].unique().tolist())
    )
    st.markdown("---")

    page = st.radio("Navigate to", [
        "📊 Executive Overview",
        "👥 Demographics",
        "💰 Financial Analysis",
        "📦 Product & Preferences",
        "🗺️ Geography & Time",
        "📋 Segment Profiles",
    ])
    st.markdown("---")
    st.caption(f"Dataset: {len(df_full):,} customers")
    st.caption("Analyst: Dipendra Adhikari")

#  FILTER 
df = df_full if selected == "All Segments" else df_full[df_full["Segmentation Group"] == selected]
seg_order = sorted(df_full["Segmentation Group"].unique())


def show(fig):
    """Render a matplotlib figure in Streamlit, then free memory."""
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

# PAGE 1 — EXECUTIVE OVERVIEW

if page == "📊 Executive Overview":
    st.title("📊 Executive Overview")
    st.caption(f"Showing: **{selected}**  |  {len(df):,} customers")
    st.markdown("---")

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Customers", f"{len(df):,}")
    c2.metric("Avg Premium",     f"₹{df['Premium Amount'].mean():,.0f}")
    c3.metric("Avg Income",      f"₹{df['Income Level'].mean():,.0f}")
    c4.metric("Avg Coverage",    f"₹{df['Coverage Amount'].mean()/1e5:.1f}L")
    c5.metric("Avg Age",         f"{df['Age'].mean():.1f} yrs")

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
        for at in autotexts:
            at.set_fontsize(9)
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
        ax.set_title("Avg Premium per Segment", fontweight="bold", fontsize=12)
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
        Customers     = ("Customer ID", "count"),
        Total_Premium = ("Premium Amount", "sum"),
        Avg_Premium   = ("Premium Amount", "mean"),
        Avg_Income    = ("Income Level",   "mean"),
    ).round(0)
    rev["Revenue_Share_%"] = (rev["Total_Premium"] / rev["Total_Premium"].sum() * 100).round(1)
    rev["Business_Label"]  = rev.index.map(BUSINESS_LABELS)
    st.dataframe(
        rev[["Business_Label", "Customers", "Total_Premium", "Avg_Premium",
             "Avg_Income", "Revenue_Share_%"]],
        use_container_width=True
    )


# PAGE 2 — DEMOGRAPHICS

elif page == "👥 Demographics":
    st.title("👥 Demographics")
    st.caption(f"Showing: **{selected}**  |  {len(df):,} customers")
    st.markdown("---")

    col1, col2 = st.columns(2)
    with col1:
        fig, ax = plt.subplots(figsize=(7, 4))
        sns.boxplot(data=df_full, x="Segmentation Group", y="Age",
                    order=seg_order, palette=PALETTE, ax=ax)
        ax.set_title("Age Distribution by Segment", fontweight="bold")
        ax.set_xlabel("")
        plt.tight_layout()
        show(fig)

    with col2:
        g_ct = pd.crosstab(df_full["Segmentation Group"], df_full["Gender"],
                           normalize="index") * 100
        fig, ax = plt.subplots(figsize=(7, 4))
        g_ct.loc[seg_order].plot(kind="bar", stacked=True, ax=ax,
                                  color=["#E24B4A", "#378ADD"],
                                  edgecolor="white", width=0.6)
        ax.set_title("Gender Split per Segment (%)", fontweight="bold")
        ax.set_xlabel("")
        ax.set_ylabel("% of Segment")
        ax.tick_params(axis="x", rotation=0)
        ax.legend(title="Gender")
        plt.tight_layout()
        show(fig)

    st.markdown("---")
    edu_ct = pd.crosstab(df_full["Segmentation Group"], df_full["Education Level"],
                         normalize="index") * 100
    fig, ax = plt.subplots(figsize=(13, 4))
    edu_ct.loc[seg_order].plot(kind="bar", ax=ax, edgecolor="white", width=0.65)
    ax.set_title("Education Level per Segment (%)", fontweight="bold")
    ax.set_xlabel("")
    ax.set_ylabel("% of Segment")
    ax.tick_params(axis="x", rotation=0)
    ax.legend(title="Education", bbox_to_anchor=(1.01, 1), fontsize=8)
    plt.tight_layout()
    show(fig)

    marital_ct = pd.crosstab(df_full["Segmentation Group"], df_full["Marital Status"],
                              normalize="index") * 100
    fig, ax = plt.subplots(figsize=(13, 4))
    marital_ct.loc[seg_order].plot(kind="bar", stacked=True, ax=ax,
                                    edgecolor="white", width=0.65)
    ax.set_title("Marital Status per Segment (%)", fontweight="bold")
    ax.set_xlabel("")
    ax.tick_params(axis="x", rotation=0)
    ax.legend(title="Marital Status", bbox_to_anchor=(1.01, 1), fontsize=8)
    plt.tight_layout()
    show(fig)



# PAGE 3 — FINANCIAL ANALYSIS

elif page == "💰 Financial Analysis":
    st.title("💰 Financial Analysis")
    st.caption(f"Showing: **{selected}**  |  {len(df):,} customers")
    st.markdown("---")

    col1, col2 = st.columns(2)
    with col1:
        fig, ax = plt.subplots(figsize=(7, 4))
        sns.boxplot(data=df_full, x="Segmentation Group", y="Income Level",
                    order=seg_order, palette=PALETTE, ax=ax)
        ax.set_title("Income Level by Segment", fontweight="bold")
        ax.set_xlabel("")
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1000:.0f}k"))
        plt.tight_layout()
        show(fig)

    with col2:
        fig, ax = plt.subplots(figsize=(7, 4))
        sns.boxplot(data=df_full, x="Segmentation Group", y="Premium Amount",
                    order=seg_order, palette=PALETTE, ax=ax)
        ax.set_title("Premium Amount by Segment", fontweight="bold")
        ax.set_xlabel("")
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1000:.0f}k"))
        plt.tight_layout()
        show(fig)

    st.markdown("---")
    st.subheader("Income vs Premium Scatter (1,500 per segment sampled)")
    fig, ax = plt.subplots(figsize=(13, 5))
    for i, seg in enumerate(seg_order):
        sub = df_full[df_full["Segmentation Group"] == seg].sample(
            min(1500, (df_full["Segmentation Group"] == seg).sum()), random_state=42
        )
        ax.scatter(sub["Income Level"], sub["Premium Amount"],
                   color=PALETTE[i], alpha=0.35, s=10, label=seg)
    ax.set_xlabel("Income Level (₹)")
    ax.set_ylabel("Premium Amount (₹)")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x/1000:.0f}k"))
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x/1000:.0f}k"))
    ax.legend(markerscale=3)
    ax.set_title("Income vs Premium by Segment", fontweight="bold")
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
                               color=["#E24B4A", "#EF9F27", "#1D9E75", "#7F77DD"],
                               edgecolor="white", width=0.7)
    ax.set_title("Income Bracket Mix per Segment (%)", fontweight="bold")
    ax.set_ylabel("% of Segment")
    ax.set_xlabel("")
    ax.tick_params(axis="x", rotation=0)
    ax.legend(title="Bracket", bbox_to_anchor=(1.01, 1), fontsize=8)
    plt.tight_layout()
    show(fig)



# PAGE 4 — PRODUCT & PREFERENCES

elif page == "📦 Product & Preferences":
    st.title("📦 Product & Preferences")
    st.caption(f"Showing: **{selected}**")
    st.markdown("---")

    col1, col2 = st.columns(2)
    with col1:
        p_ct = pd.crosstab(df_full["Segmentation Group"], df_full["Policy Type"],
                           normalize="index") * 100
        fig, ax = plt.subplots(figsize=(7, 4))
        p_ct.loc[seg_order].plot(kind="bar", ax=ax, color=PALETTE,
                                  edgecolor="white", width=0.65)
        ax.set_title("Policy Type per Segment (%)", fontweight="bold")
        ax.set_xlabel("")
        ax.tick_params(axis="x", rotation=0)
        ax.legend(title="Policy", fontsize=8)
        plt.tight_layout()
        show(fig)

    with col2:
        fig, ax = plt.subplots(figsize=(7, 4))
        sns.boxplot(data=df_full, x="Segmentation Group", y="Coverage Amount",
                    order=seg_order, palette=PALETTE, ax=ax)
        ax.set_title("Coverage Amount by Segment", fontweight="bold")
        ax.set_xlabel("")
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1e5:.1f}L"))
        plt.tight_layout()
        show(fig)

    st.markdown("---")
    for col_name, title in [
        ("Preferred Communication Channel", "Communication Channel Preference (%)"),
        ("Preferred Contact Time",          "Preferred Contact Time (%)"),
        ("Preferred Language",              "Preferred Language (%)"),
    ]:
        ct = pd.crosstab(df_full["Segmentation Group"], df_full[col_name],
                         normalize="index") * 100
        fig, ax = plt.subplots(figsize=(13, 3.5))
        ct.loc[seg_order].plot(kind="bar", ax=ax, edgecolor="white", width=0.65)
        ax.set_title(title, fontweight="bold")
        ax.set_xlabel("")
        ax.set_ylabel("% of Segment")
        ax.tick_params(axis="x", rotation=0)
        ax.legend(bbox_to_anchor=(1.01, 1), fontsize=8)
        plt.tight_layout()
        show(fig)


# PAGE 5 — GEOGRAPHY & TIME

elif page == "🗺️ Geography & Time":
    st.title("🗺️ Geography & Time")
    st.caption(f"Showing: **{selected}**")
    st.markdown("---")

    col1, col2 = st.columns([1.2, 1])
    with col1:
        top15 = df["Geographic Information"].value_counts().head(15).reset_index()
        top15.columns = ["Region", "Count"]
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.barh(top15["Region"][::-1], top15["Count"][::-1],
                color="#7F77DD", edgecolor="white")
        ax.set_title("Top 15 Regions by Customer Count", fontweight="bold")
        ax.set_xlabel("Customers")
        plt.tight_layout()
        show(fig)

    with col2:
        monthly = df.groupby("purchase_month").size().reset_index(name="count")
        month_labels = ["Jan","Feb","Mar","Apr","May","Jun",
                        "Jul","Aug","Sep","Oct","Nov","Dec"]
        fig, ax = plt.subplots(figsize=(6, 6))
        ax.bar(monthly["purchase_month"], monthly["count"],
               color="#1D9E75", edgecolor="white")
        ax.set_xticks(range(1, 13))
        ax.set_xticklabels(month_labels, rotation=45, ha="right", fontsize=8)
        ax.set_title("Purchases by Month", fontweight="bold")
        ax.set_ylabel("Customers")
        plt.tight_layout()
        show(fig)

    st.markdown("---")
    st.subheader("Annual Purchase Trend by Segment")
    yearly = df_full.groupby(["purchase_year", "Segmentation Group"]).size().reset_index(name="count")
    fig, ax = plt.subplots(figsize=(13, 5))
    for i, seg in enumerate(seg_order):
        sub = yearly[yearly["Segmentation Group"] == seg]
        ax.plot(sub["purchase_year"], sub["count"],
                marker="o", color=PALETTE[i], label=seg, linewidth=2)
    ax.set_title("YoY Purchase Trend per Segment", fontweight="bold")
    ax.set_xlabel("Year")
    ax.set_ylabel("Customers")
    ax.legend()
    plt.tight_layout()
    show(fig)


# PAGE 6 — SEGMENT PROFILES

elif page == "📋 Segment Profiles":
    st.title("📋 Segment Profiles & Recommendations")
    st.markdown("---")

    NUM_COLS = ["Age", "Income Level", "Coverage Amount", "Premium Amount"]
    profile  = df_full.groupby("Segmentation Group")[NUM_COLS].mean()

    from sklearn.preprocessing import MinMaxScaler
    norm = pd.DataFrame(
        MinMaxScaler().fit_transform(profile),
        index=profile.index,
        columns=["Age", "Income", "Coverage", "Premium"],
    )

    col1, col2 = st.columns(2)
    with col1:
        fig, ax = plt.subplots(figsize=(7, 4))
        norm.T.plot(kind="bar", ax=ax, color=PALETTE, edgecolor="white", width=0.7)
        ax.set_title("Segment Profiles (normalised 0–1)", fontweight="bold")
        ax.set_ylabel("Normalised Mean")
        ax.set_xticklabels(["Age", "Income", "Coverage", "Premium"], rotation=0)
        ax.legend(title="Segment", fontsize=8)
        plt.tight_layout()
        show(fig)

    with col2:
        fig, ax = plt.subplots(figsize=(7, 4))
        sns.heatmap(norm, annot=profile.values.round(0), fmt=".0f",
                    cmap="YlOrRd", ax=ax, linewidths=0.5, annot_kws={"size": 9})
        ax.set_title("Heatmap (colour = rank, number = raw value)", fontweight="bold")
        ax.set_xticklabels(["Age", "Income", "Coverage", "Premium"], rotation=15)
        plt.tight_layout()
        show(fig)

    st.markdown("---")
    st.subheader("Business Labels & Actions per Segment")
    for seg, (action, desc) in RECOMMENDATIONS.items():
        label = BUSINESS_LABELS[seg]
        row   = profile.loc[seg]
        with st.expander(f"{seg} — {label}  |  Action: **{action}**", expanded=False):
            ca, cb = st.columns([1, 3])
            with ca:
                st.metric("Avg Income",   f"₹{row['Income Level']:,.0f}")
                st.metric("Avg Premium",  f"₹{row['Premium Amount']:,.0f}")
                st.metric("Avg Coverage", f"₹{row['Coverage Amount']/1e5:.1f}L")
                st.metric("Avg Age",      f"{row['Age']:.1f} yrs")
            with cb:
                st.markdown(f"**Priority Action:** `{action}`")
                st.markdown(desc)

    st.markdown("---")
    csv = df_full.to_csv(index=False).encode("utf-8")
    st.download_button(
        label     = "⬇️ Download Full Labelled Dataset (CSV)",
        data      = csv,
        file_name = "customer_segmentation_LABELLED.csv",
        mime      = "text/csv",
    )