import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st


st.set_page_config(
    page_title="Thailand Internet Usage Analytics",
    page_icon="📊",
    layout="wide",
)

DATA = [
    (2002, 4800000), (2003, 6000000), (2004, 6970000),
    (2005, 9909000), (2006, 11413000), (2007, 13416000),
    (2008, 16100000), (2009, 18300000), (2010, 19299427),
    (2011, 21165365), (2012, 23000000), (2013, 26100000),
    (2014, 27600000), (2015, 39500000), (2016, 43900000),
    (2017, 45500000), (2018, 47500000), (2019, 50100000),
    (2020, 49531895), (2021, 52160445), (2022, 57975375),
    (2023, 61693794), (2024, 60170000), (2025, 60370000),
]


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.DataFrame(DATA, columns=["year", "q4"])
    df["q1"] = np.nan
    df["q2"] = np.nan
    df["q3"] = np.nan
    df["average"] = df["q4"]
    return df


def format_number(value: float) -> str:
    return f"{value:,.0f}"


def format_millions(value: float) -> str:
    return f"{value / 1_000_000:.2f}M"


def line_chart(df: pd.DataFrame, column: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["year"],
        y=df[column],
        mode="lines+markers",
        name="จำนวนผู้ใช้งาน",
        line={"color": "#0284c7", "width": 3},
        marker={"size": 7, "color": "#0369a1"},
        fill="tozeroy",
        fillcolor="rgba(14, 165, 233, 0.10)",
    ))
    fig.update_layout(
        height=330,
        margin={"l": 20, "r": 20, "t": 20, "b": 20},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="white",
        hovermode="x unified",
        xaxis={"title": "ปี", "dtick": 2},
        yaxis={"title": "จำนวนผู้ใช้งาน", "tickformat": "~s"},
        legend={"orientation": "h", "y": 1.08},
    )
    return fig


def bar_chart(df: pd.DataFrame, column: str) -> go.Figure:
    recent = df.tail(10)
    fig = go.Figure(go.Bar(
        x=recent["year"],
        y=recent[column],
        marker={"color": recent[column], "colorscale": "Blues"},
        text=recent[column].map(format_millions),
        textposition="outside",
    ))
    fig.update_layout(
        height=330,
        margin={"l": 20, "r": 20, "t": 20, "b": 20},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="white",
        xaxis={"title": "ปี", "dtick": 1},
        yaxis={"title": "จำนวนผู้ใช้งาน", "tickformat": "~s"},
    )
    return fig


def forecast_models(df: pd.DataFrame, column: str, forecast_years: int):
    x = df["year"].to_numpy(dtype=float)
    y = df[column].to_numpy(dtype=float)

    linear = np.poly1d(np.polyfit(x, y, 1))
    polynomial = np.poly1d(np.polyfit(x, y, 2))

    future_years = np.arange(int(x[-1]) + 1, int(x[-1]) + forecast_years + 1)
    linear_values = np.maximum(linear(future_years), 0)
    polynomial_values = np.maximum(polynomial(future_years), 0)

    forecast_df = pd.DataFrame({
        "ปี (ค.ศ.)": future_years,
        "พ.ศ.": future_years + 543,
        "Linear Regression": linear_values,
        "Polynomial Degree 2": polynomial_values,
        "ส่วนต่าง": polynomial_values - linear_values,
    })
    forecast_df = forecast_df.set_index("ปี (ค.ศ.)", drop=True)
    return linear, polynomial, future_years, forecast_df


st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Prompt:wght@300;400;500;600;700&family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Prompt', 'Inter', sans-serif;
    }

    .stApp {
        background: #f4f7fb;
        color: #1e293b;
    }

    header[data-testid="stHeader"] {
        background: #ffffff;
        border-bottom: 1px solid #e2e8f0;
    }

    [data-testid="stSidebar"] {
        background: #ffffff;
        border-right: 1px solid #e2e8f0;
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.25rem;
    }

    .block-container {
        max-width: 1600px;
        padding: 1.5rem 2rem 3rem 2rem;
    }

    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 16px;
        box-shadow: 0 2px 10px rgba(15,23,42,.04);
    }

    div[data-testid="stMetricLabel"] {
        color: #64748b;
        font-size: 0.75rem;
        font-weight: 500;
    }

    div[data-testid="stMetricValue"] {
        color: #0f172a;
        font-size: 1.65rem;
        font-weight: 700;
    }

    div[data-testid="stMetricDelta"] {
        font-size: 0.72rem;
    }

    [data-baseweb="tab-list"] {
        background: transparent;
        border-bottom: 1px solid #e2e8f0;
        gap: 8px;
    }

    [data-baseweb="tab"] {
        border-radius: 12px 12px 0 0;
        color: #475569;
        font-size: 0.875rem;
        font-weight: 500;
    }

    [aria-selected="true"][data-baseweb="tab"] {
        background: #ffffff;
        color: #0369a1;
        border: 1px solid #e2e8f0;
        border-bottom: 3px solid #0369a1;
    }

    div[data-testid="stPlotlyChart"],
    div[data-testid="stDataFrame"],
    [data-testid="stTable"] {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 8px;
        box-shadow: 0 2px 10px -2px rgba(15,23,42,.04);
    }

    [data-testid="stTabs"] {
        margin-top: 0.75rem;
    }

    h1 {
        color: #0f172a;
        font-size: 1.35rem !important;
        font-weight: 700 !important;
    }

    h2, h3 {
        color: #1e293b;
    }

    .stButton button {
        border-radius: 12px;
        border: 1px solid #e2e8f0;
        color: #475569;
    }

    .stDownloadButton button {
        border-radius: 12px;
        background: #0284c7;
        color: #ffffff;
        border: none;
    }

    .stDownloadButton button:hover {
        background: #0369a1;
        color: #ffffff;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

df = load_data()

st.markdown(
    """
    <div style="
        display:flex; align-items:center; gap:12px;
        background:#ffffff; border:1px solid #e2e8f0; border-radius:16px;
        padding:14px 18px; margin-bottom:16px;
        box-shadow:0 2px 10px -2px rgba(15,23,42,.04);
    ">
        <div style="
            width:42px; height:42px; border-radius:12px;
            background:#f0f9ff; border:1px solid #e0f2fe;
            display:flex; align-items:center; justify-content:center;
            color:#0284c7; font-size:20px;
        ">▥</div>
        <div>
            <div style="font-size:18px; line-height:1.2; font-weight:700; color:#0f172a;">
                Thailand Internet Usage Analytics
            </div>
            <div style="font-size:12px; margin-top:4px; color:#64748b;">
                ข้อมูลพฤติกรรมการใช้งานอินเทอร์เน็ตในประเทศไทย (กสทช. / NBTC)
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("ตัวกรองข้อมูล")
    year_start, year_end = st.select_slider(
        "ช่วงปี",
        options=sorted(df["year"].tolist()),
        value=(2002, 2025),
    )
    agg_method = st.radio(
        "วิธีสรุปรายปี",
        ["ไตรมาสล่าสุด (Q4)", "ค่าเฉลี่ยทั้งปี"],
        index=0,
    )
    forecast_years = st.slider("ระยะเวลาพยากรณ์", 1, 5, 3)

    if st.button("รีเซ็ตตัวกรอง"):
        st.rerun()

    st.download_button(
        "ดาวน์โหลดข้อมูล CSV",
        data=df.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"thailand_internet_users_{year_start}_{year_end}.csv",
        mime="text/csv",
        width="stretch",
    )

column = "q4" if agg_method.startswith("ไตรมาส") else "average"
filtered = df[(df["year"] >= year_start) & (df["year"] <= year_end)].copy()
values = filtered[column].dropna()

latest = values.iloc[-1]
previous = values.iloc[-2] if len(values) > 1 else np.nan
yoy = ((latest - previous) / previous * 100) if len(values) > 1 else np.nan
peak_row = filtered.loc[filtered[column].idxmax()]

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric(
    f"ผู้ใช้งานล่าสุด ({int(filtered.iloc[-1]['year'])})",
    format_number(latest),
    f"{yoy:+.2f}% YoY" if np.isfinite(yoy) else "ไม่มีปีก่อนหน้า",
)
kpi2.metric("ค่าเฉลี่ยรายปี", format_number(values.mean()))
kpi3.metric("ค่ามัธยฐาน", format_number(values.median()))
kpi4.metric(
    f"จุดสูงสุด ({int(peak_row['year'])})",
    format_number(peak_row[column]),
)

tab_visual, tab_forecast, tab_stats, tab_dataset = st.tabs([
    "Visualizations",
    "Forecasting",
    "Statistics & Notes",
    "Dataset",
])

with tab_visual:
    chart_left, chart_right = st.columns(2)
    with chart_left:
        st.subheader(f"แนวโน้มจำนวนผู้ใช้งานรายปี ({year_start}–{year_end})")
        st.plotly_chart(line_chart(filtered, column), width="stretch")
    with chart_right:
        st.subheader("เปรียบเทียบ 10 ปีล่าสุด")
        st.plotly_chart(bar_chart(filtered, column), width="stretch")

    chart_left, chart_right = st.columns(2)
    with chart_left:
        st.subheader("Area Chart: การเติบโตสะสมระยะยาว")
        area = go.Figure()
        area.add_trace(go.Scatter(
            x=filtered["year"],
            y=filtered[column],
            mode="lines",
            fill="tozeroy",
            line={"color": "#0891b2", "width": 3},
            fillcolor="rgba(6, 182, 212, 0.18)",
        ))
        area.update_layout(
            height=330,
            margin={"l": 20, "r": 20, "t": 20, "b": 20},
            yaxis={"tickformat": "~s"},
            xaxis={"dtick": 2},
        )
        st.plotly_chart(area, width="stretch")

    with chart_right:
        st.subheader("Heatmap: รายไตรมาสและปี")
        heatmap_values = filtered[["year", "q1", "q2", "q3", "q4"]].set_index("year")
        heatmap_values = heatmap_values[["q1", "q2", "q3", "q4"]].T
        heatmap_values = heatmap_values.fillna(0)
        heatmap = go.Figure(go.Heatmap(
            z=heatmap_values.values,
            x=heatmap_values.columns,
            y=["Q1", "Q2", "Q3", "Q4"],
            colorscale="Blues",
            text=[[format_millions(v) if v else "ไม่มีข้อมูล" for v in row] for row in heatmap_values.values],
            texttemplate="%{text}",
            hovertemplate="ปี %{x}<br>%{y}: %{z:,.0f}<extra></extra>",
        ))
        heatmap.update_layout(
            height=330,
            margin={"l": 20, "r": 20, "t": 20, "b": 20},
            xaxis={"dtick": 1},
        )
        st.plotly_chart(heatmap, width="stretch")

with tab_forecast:
    linear, polynomial, future_years, forecast_table = forecast_models(
        filtered, column, forecast_years
    )
    last_year = int(filtered["year"].iloc[-1])
    st.subheader(
        f"พยากรณ์ปี {last_year + 1}–{last_year + forecast_years}: "
        "Linear vs Polynomial Regression"
    )

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=filtered["year"], y=filtered[column], mode="lines+markers",
        name="ข้อมูลจริง", line={"color": "#0369a1", "width": 3},
    ))
    fig.add_trace(go.Scatter(
        x=future_years, y=linear(future_years).clip(min=0), mode="lines+markers",
        name="Linear Regression", line={"color": "#10b981", "width": 3, "dash": "dash"},
    ))
    fig.add_trace(go.Scatter(
        x=future_years, y=polynomial(future_years).clip(min=0), mode="lines+markers",
        name="Polynomial Degree 2", line={"color": "#9333ea", "width": 3},
    ))
    fig.update_layout(
        height=420,
        margin={"l": 20, "r": 20, "t": 20, "b": 20},
        hovermode="x unified",
        yaxis={"tickformat": "~s"},
    )
    st.plotly_chart(fig, width="stretch")

    display_forecast = forecast_table.reset_index().copy()
    display_forecast["Linear Regression"] = display_forecast["Linear Regression"].map(format_number)
    display_forecast["Polynomial Degree 2"] = display_forecast["Polynomial Degree 2"].map(format_number)
    display_forecast["ส่วนต่าง"] = display_forecast["ส่วนต่าง"].map(format_number)
    st.dataframe(display_forecast, width="stretch", hide_index=True)

with tab_stats:
    st.subheader("สถิติเชิงพรรณนา")
    stats = pd.DataFrame({
        "ตัวชี้วัด": ["Minimum", "Maximum", "Mean", "Median", "Standard Deviation"],
        "ค่า": [
            format_number(values.min()),
            format_number(values.max()),
            format_number(values.mean()),
            format_number(values.median()),
            format_number(values.std(ddof=0)),
        ],
        "คำอธิบาย": [
            "ค่าต่ำสุดในช่วงข้อมูล",
            "ค่าสูงสุดในช่วงข้อมูล",
            "ค่าเฉลี่ยเลขคณิต",
            "ค่ากลางของชุดข้อมูล",
            "ส่วนเบี่ยงเบนมาตรฐาน",
        ],
    })
    st.dataframe(stats, width="stretch", hide_index=True)

    st.info(
        "แหล่งข้อมูล: อ้างอิงแนวโน้มข้อมูลผู้ใช้งานอินเทอร์เน็ตในประเทศไทย "
        "จากสำนักงาน กสทช. (NBTC) และข้อมูลจำลองสำหรับ Visual Analytics ปี 2002–2025"
    )
    st.warning(
        "โมเดลพยากรณ์คำนวณจากข้อมูลประวัติศาสตร์ตามช่วงปีที่เลือก "
        "อาจไม่สะท้อนปัจจัยภายนอก เช่น นโยบายหรือเทคโนโลยีใหม่"
    )

with tab_dataset:
    st.subheader(f"ตารางข้อมูลทั้งหมด ({year_start}–{year_end})")
    search = st.text_input("ค้นหาปี", placeholder="เช่น 2023")
    table = filtered.copy()
    if search:
        table = table[table["year"].astype(str).str.contains(search.strip(), regex=False)]

    display_table = table[["year", "q1", "q2", "q3", "q4"]].copy()
    display_table.columns = ["ปี", "Q1", "Q2", "Q3", "Q4"]
    display_table = display_table.set_index("ปี")
    st.caption(f"แสดง {len(table)} รายการ")
    st.dataframe(display_table, width="stretch")
