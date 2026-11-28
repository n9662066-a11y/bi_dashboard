From pathlib import Path
Import pandas as pd
Import plotly.express as px
Import streamlit as st

St.set_page_config(
    Page_title=”Executive Sales BI Dashboard”,
    Page_icon=”📊”,
    Layout=”wide”,
)

St.markdown(
    “””
    <style>
    .main-header {
        Font-size: 2rem;
        Font-weight: 700;
        Margin-bottom: 0.2rem;
    }
    .sub-header {
        Color: #6c757d;
        Font-size: 1rem;
        Margin-bottom: 1.2rem;
    }
    </style>
    “””,
    Unsafe_allow_html=True,
)


@st.cache_data
Def load_data(csv_path: Path) -> pd.DataFrame:
    Df = pd.read_csv(csv_path)
    Df[“Date”] = pd.to_datetime(df[“Date”])
    Df[“Profit_Margin_%”] = (df[“Profit”] / df[“Sales”].replace(0, pd.NA)) * 100
    Return df


BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / “data” / “sales_data.csv”

Try:
    Df = load_data(DATA_PATH)
Except FileNotFoundError:
    St.error(“لم يتم العثور على ملف البيانات في المسار `data/sales_data.csv`.”)
    St.stop()

St.markdown(‘<div class=”main-header”>📊 Executive Sales BI Dashboard</div>’, unsafe_allow_html=True)
St.markdown(
    ‘<div class=”sub-header”>لوحة مؤشرات الأداء التنفيذية للمبيعات والأرباح</div>’,
    Unsafe_allow_html=True,
)

# --- Sidebar Filters (3 Filters) ---
St.sidebar.header(“🔎 فلاتر البيانات”)

Regions = sorted(df[“Region”].dropna().unique().tolist())
Categories = sorted(df[“Category”].dropna().unique().tolist())
Products = sorted(df[“Product”].dropna().unique().tolist())

Selected_regions = st.sidebar.multiselect(“المنطقة (Region)”, options=regions, default=regions)
Selected_categories = st.sidebar.multiselect(“الفئة (Category)”, options=categories, default=categories)
Selected_products = st.sidebar.multiselect(“المنتج (Product)”, options=products, default=products)

Filtered_df = df[
    Df[“Region”].isin(selected_regions)
    & df[“Category”].isin(selected_categories)
    & df[“Product”].isin(selected_products)
].copy()

# --- Empty-State Handling ---
If filtered_df.empty:
    St.warning(“⚠️ لا توجد بيانات مطابقة للفلاتر المختارة حالياً. جرّبي اختيار فلاتر أخرى من القائمة الجانبية.”)
    St.stop()

# --- KPI Metric Cards (4 KPIs with Deltas) ---
Total_sales = filtered_df[“Sales”].sum()
Total_profit = filtered_df[“Profit”].sum()
Total_qty = filtered_df[“Quantity”].sum()
Avg_margin = (total_profit / total_sales * 100) if total_sales > 0 else 0.0

Overall_sales = df[“Sales”].sum()
Overall_profit = df[“Profit”].sum()
Overall_qty = df[“Quantity”].sum()
Overall_margin = (overall_profit / overall_sales * 100) if overall_sales > 0 else 0.0

Col1, col2, col3, col4 = st.columns(4)
Col1.metric(“إجمالي المبيعات (Sales)”, f”{total_sales:,.0f}”, delta=f”{total_sales – overall_sales:,.0f} vs الكلي”)
Col2.metric(“إجمالي الأرباح (Profit)”, f”{total_profit:,.0f}”, delta=f”{total_profit – overall_profit:,.0f} vs الكلي”)
Col3.metric(“إجمالي الكميات (Quantity)”, f”{total_qty:,}”, delta=f”{total_qty – overall_qty:,} vs الكلي”)
Col4.metric(“هامش الربح (Profit Margin)”, f”{avg_margin:.1f}%”, delta=f”{avg_margin – overall_margin:.1f}% vs الكلي”)

St.divider()

# --- Interactive Plotly Visuals (3 Charts: Trend, Comparison, Relationship) ---
Trend_df = (
    Filtered_df.groupby(“Date”, as_index=False)[“Sales”]
    .sum()
    .sort_values(“Date”)
)
Fig_trend = px.line(
    Trend_df,
    X=”Date”,
    Y=”Sales”,
    Markers=True,
    Title=”1. اتجاه المبيعات عبر الزمن (Sales Trend Over Time)”,
)
Fig_trend.update_layout(xaxis_title=”التاريخ”, yaxis_title=”المبيعات”, hovermode=”x unified”)
St.plotly_chart(fig_trend, use_container_width=True)

C_left, c_right = st.columns(2)

With c_left:
    Comp_df = (
        Filtered_df.groupby(“Category”, as_index=False)[[“Sales”, “Profit”]]
        .sum()
        .sort_values(“Sales”, ascending=False)
    )
    Fig_comp = px.bar(
        Comp_df,
        X=”Category”,
        Y=[“Sales”, “Profit”],
        Barmode=”group”,
        Title=”2. مقارنة المبيعات والأرباح حسب الفئة (Category Comparison)”,
    )
    Fig_comp.update_layout(xaxis_title=”الفئة”, yaxis_title=”القيمة”)
    St.plotly_chart(fig_comp, use_container_width=True)

With c_right:
    Rel_df = (
        Filtered_df.groupby([“Product”, “Category”], as_index=False)[[“Sales”, “Profit”, “Quantity”]]
        .sum()
    )
    Fig_rel = px.scatter(
        Rel_df,
        X=”Sales”,
        Y=”Profit”,
        Size=”Quantity”,
        Color=”Category”,
        Hover_name=”Product”,
        Title=”3. العلاقة بين المبيعات والأرباح حسب المنتج (Sales vs. Profit)”,
    )
    Fig_rel.update_layout(xaxis_title=”المبيعات”, yaxis_title=”الأرباح”)
    St.plotly_chart(fig_rel, use_container_width=True)

# --- Automated Insight Callout ---
Top_category_row = (
    Filtered_df.groupby(“Category”, as_index=False)[“Sales”]
    .sum()
    .sort_values(“Sales”, ascending=False)
    .iloc[0]
)
Top_product_row = (
    Filtered_df.groupby(“Product”, as_index=False)[“Profit”]
    .sum()
    .sort_values(“Profit”, ascending=False)
    .iloc[0]
)

St.info(
    F”💡 **ملخص تلقائي للنتائج الحالية:** أعلى فئة في المبيعات هي **{top_category_row[‘Category’]}** “
    F”بمبيعات **{top_category_row[‘Sales’]:,.0f}**، وأعلى منتج من حيث الربح هو **{top_product_row[‘Product’]}** “
    F”بأرباح **{top_product_row[‘Profit’]:,.0f}**.”
)

# --- Filtered Data Preview & CSV Download ---
With st.expander(“📄 عرض البيانات المفلترة وتحميلها”):
    St.dataframe(filtered_df, use_container_width=True)
    Csv_bytes = filtered_df.to_csv(index=False).encode(“utf-8”)
    St.download_button(
        Label=”⬇️ تحميل البيانات المفلترة (CSV)”,
        Data=csv_bytes,
        File_name=”filtered_sales_data.csv”,
        Mime=”text/csv”,
    )
