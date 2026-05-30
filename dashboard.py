import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
import time

st.set_page_config(page_title="실시간 매출 대시보드", layout="wide")

st.title("📊 실시간 매출 대시보드")
st.caption(f"마지막 업데이트: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# 사이드바
with st.sidebar:
    st.header("⚙️ 설정")
    refresh_sec = st.slider("자동 새로고침 (초)", 1, 30, 5)
    date_range = st.selectbox("기간", ["최근 7일", "최근 30일", "최근 90일"])
    auto_refresh = st.toggle("자동 새로고침", value=True)

days_map = {"최근 7일": 7, "최근 30일": 30, "최근 90일": 90}
n_days = days_map[date_range]

# 샘플 데이터 생성
random.seed(int(time.time()) if auto_refresh else 42)

dates = [datetime.today() - timedelta(days=i) for i in range(n_days - 1, -1, -1)]

categories = ["전자기기", "의류", "식품", "생활용품"]
daily_data = []
for d in dates:
    for cat in categories:
        base = {"전자기기": 500, "의류": 300, "식품": 200, "생활용품": 150}[cat]
        sales = base + random.randint(-50, 100) + (10 if d.weekday() >= 5 else 0)
        daily_data.append({"날짜": d, "카테고리": cat, "매출": sales, "건수": random.randint(10, 80)})

df = pd.DataFrame(daily_data)
today_df = df[df["날짜"] == df["날짜"].max()]
yesterday_df = df[df["날짜"] == df["날짜"].max() - timedelta(days=1)]

total_today = today_df["매출"].sum()
total_yesterday = yesterday_df["매출"].sum()
delta_pct = (total_today - total_yesterday) / total_yesterday * 100

# KPI 카드
col1, col2, col3, col4 = st.columns(4)
col1.metric("오늘 총매출", f"₩{total_today:,}만", f"{delta_pct:+.1f}%")
col2.metric("주문 건수", f"{today_df['건수'].sum():,}건", f"{random.randint(-5,15):+d}건")
col3.metric("평균 단가", f"₩{total_today // today_df['건수'].sum():,}만", f"{random.randint(-3,8):+d}%")
col4.metric("카테고리 수", f"{len(categories)}개", "")

st.divider()

# 차트 행 1
col_left, col_right = st.columns([2, 1])

with col_left:
    st.subheader("📈 일별 매출 추이")
    daily_total = df.groupby("날짜")["매출"].sum().reset_index()
    fig_line = px.line(daily_total, x="날짜", y="매출", markers=True,
                       color_discrete_sequence=["#4F8EF7"])
    fig_line.update_layout(margin=dict(t=10, b=10), height=300)
    st.plotly_chart(fig_line, use_container_width=True)

with col_right:
    st.subheader("🥧 카테고리 비중")
    cat_total = today_df.groupby("카테고리")["매출"].sum().reset_index()
    fig_pie = px.pie(cat_total, names="카테고리", values="매출", hole=0.45,
                     color_discrete_sequence=px.colors.qualitative.Pastel)
    fig_pie.update_layout(margin=dict(t=10, b=10), height=300)
    st.plotly_chart(fig_pie, use_container_width=True)

# 차트 행 2
col_l2, col_r2 = st.columns(2)

with col_l2:
    st.subheader("📊 카테고리별 매출 비교")
    cat_daily = df.groupby(["날짜", "카테고리"])["매출"].sum().reset_index()
    fig_bar = px.bar(cat_daily, x="날짜", y="매출", color="카테고리", barmode="stack",
                     color_discrete_sequence=px.colors.qualitative.Set2)
    fig_bar.update_layout(margin=dict(t=10, b=10), height=280)
    st.plotly_chart(fig_bar, use_container_width=True)

with col_r2:
    st.subheader("🔥 카테고리별 성과")
    cat_summary = df.groupby("카테고리").agg(총매출=("매출", "sum"), 총건수=("건수", "sum")).reset_index()
    cat_summary["평균단가"] = (cat_summary["총매출"] / cat_summary["총건수"]).round(1)
    fig_scatter = px.scatter(cat_summary, x="총건수", y="총매출", size="평균단가",
                             color="카테고리", text="카테고리",
                             color_discrete_sequence=px.colors.qualitative.Bold)
    fig_scatter.update_traces(textposition="top center")
    fig_scatter.update_layout(margin=dict(t=10, b=10), height=280)
    st.plotly_chart(fig_scatter, use_container_width=True)

# 데이터 테이블
with st.expander("📋 원본 데이터 보기"):
    st.dataframe(
        df.sort_values("날짜", ascending=False).head(50),
        use_container_width=True,
        hide_index=True
    )

# 자동 새로고침
if auto_refresh:
    time.sleep(refresh_sec)
    st.rerun()
