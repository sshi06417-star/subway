
import os
import platform
from datetime import date, datetime, timedelta
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import requests
import streamlit as st
from dotenv import load_dotenv
from matplotlib.ticker import StrMethodFormatter


# API 인증키 설정
env_file = Path(__file__).resolve().parent / ".env"
load_dotenv(env_file)

API_KEY = os.getenv("seoulkey")

if not API_KEY:
    try:
        API_KEY = st.secrets["seoulkey"]
    except (KeyError, FileNotFoundError):
        API_KEY = None

SERVICE = "CardSubwayStatsNew"


# 한글 폰트 설정
def set_font():
    font_map = {
        "Windows": "Malgun Gothic",
        "Darwin": "AppleGothic",
        "Linux": "NanumGothic"
    }

    plt.rcParams["font.family"] = font_map.get(
        platform.system(), "NanumGothic"
    )

    plt.rcParams["axes.unicode_minus"] = False


# 서울시 지하철 Open API 데이터 조회
@st.cache_data(show_spinner=False, ttl=3600)
def get_subway_data(date_str, api_key):

    api_url = (
        f"http://openapi.seoul.go.kr:8088/"
        f"{api_key}/json/{SERVICE}/1/1000/{date_str}/"
    )

    try:
        response = requests.get(api_url, timeout=20)
        response.raise_for_status()

        result = response.json()

        service_data = result.get(SERVICE, {})
        records = service_data.get("row", [])

        if not records:
            error = result.get(
                "RESULT",
                service_data.get("RESULT", {})
            )

            return None, error.get(
                "MESSAGE",
                "해당 날짜의 데이터가 없습니다."
            )

        return pd.DataFrame(records), None

    except requests.exceptions.JSONDecodeError:
        return None, (
            "JSON 데이터 형식이 올바르지 않습니다. "
            "API 주소와 인증키를 확인해주세요."
        )

    except requests.exceptions.RequestException:
        return None, "API 연결 중 오류가 발생했습니다."


# 데이터 전처리
def prepare_data(df):

    text_columns = [
        "USE_YMD",
        "SBWY_ROUT_LN_NM",
        "SBWY_STNS_NM",
        "REG_YMD"
    ]

    number_columns = [
        "GTON_TNOPE",
        "GTOFF_TNOPE"
    ]

    df = df.copy()

    required_columns = [
        "SBWY_ROUT_LN_NM",
        "SBWY_STNS_NM",
        "GTON_TNOPE",
        "GTOFF_TNOPE"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "필수 데이터 항목이 없습니다: "
            + ", ".join(missing_columns)
        )

    for col in text_columns:
        if col in df.columns:
            df[col] = df[col].astype("string")

    df[number_columns] = df[number_columns].apply(
        pd.to_numeric,
        errors="coerce"
    )

    df["총승객수"] = (
        df["GTON_TNOPE"]
        + df["GTOFF_TNOPE"]
    )

    return df


# 이용객 상위 10개 역·호선
def get_top10(df):

    columns = [
        "GTON_TNOPE",
        "GTOFF_TNOPE",
        "총승객수"
    ]

    ranking = (
        df.groupby(
            ["SBWY_STNS_NM", "SBWY_ROUT_LN_NM"]
        )[columns]
        .sum()
        .nlargest(10, "총승객수")
        .reset_index()
    )

    ranking["역명(호선명)"] = (
        ranking["SBWY_STNS_NM"]
        + "("
        + ranking["SBWY_ROUT_LN_NM"]
        + ")"
    )

    return ranking


# 그래프 생성
def draw_graph(date_str, ranking):

    set_font()

    x = list(range(len(ranking)))

    station_labels = ranking["역명(호선명)"]
    total = ranking["총승객수"]
    boarding = ranking["GTON_TNOPE"]
    alighting = ranking["GTOFF_TNOPE"]

    fig, left_ax = plt.subplots(figsize=(14, 7))

    bars = left_ax.bar(
        x,
        total,
        width=0.65,
        color="lightsteelblue",
        edgecolor="steelblue",
        label="총승객수"
    )

    left_ax.set_xlabel("지하철역 및 호선")
    left_ax.set_ylabel("총 이용객 수(명)")
    left_ax.set_xticks(x)

    left_ax.set_xticklabels(
        station_labels,
        rotation=35,
        ha="right"
    )

    left_ax.set_ylim(
        0,
        max(total.max() * 1.2, 1)
    )

    left_ax.yaxis.set_major_formatter(
        StrMethodFormatter("{x:,.0f}")
    )

    left_ax.grid(
        axis="y",
        linestyle="--",
        alpha=0.3
    )

    left_ax.set_axisbelow(True)

    left_ax.bar_label(
        bars,
        labels=[f"{v:,.0f}" for v in total],
        padding=4,
        fontsize=9
    )

    # 오른쪽 Y축
    right_ax = left_ax.twinx()

    boarding_line, = right_ax.plot(
        x,
        boarding,
        color="darkorange",
        marker="D",
        linewidth=2,
        markersize=6,
        label="승차 인원"
    )

    alighting_line, = right_ax.plot(
        x,
        alighting,
        color="seagreen",
        marker="^",
        linewidth=2,
        markersize=6,
        label="하차 인원"
    )

    right_ax.set_ylabel("승하차 인원(명)")

    max_passengers = max(
        boarding.max(),
        alighting.max()
    )

    right_ax.set_ylim(
        0,
        max(max_passengers * 1.25, 1)
    )

    right_ax.yaxis.set_major_formatter(
        StrMethodFormatter("{x:,.0f}")
    )

    left_ax.legend(
        [bars, boarding_line, alighting_line],
        ["총승객수", "승차 인원", "하차 인원"],
        loc="upper center",
        ncol=3,
        frameon=True
    )

    formatted_date = datetime.strptime(
        date_str,
        "%Y%m%d"
    ).strftime("%Y년 %m월 %d일")

    left_ax.set_title(
        f"[{formatted_date}] 지하철 이용객 상위 10개 역·호선",
        fontsize=15,
        pad=20
    )

    fig.tight_layout()

    return fig


# 메인 프로그램
def main():

    st.set_page_config(
        page_title="지하철 승하차 인원 분석",
        layout="wide"
    )

    st.markdown(
        "<style>.block-container { padding-top: 1.5rem; }</style>",
        unsafe_allow_html=True
    )

    today = date.today()

    # 사이드바 날짜 선택
    with st.sidebar:

        st.header("조회 조건")

        selected_date = st.date_input(
            "사용일자 선택",
            value=today - timedelta(days=7),
            min_value=date(2024, 1, 1),
            max_value=today
        )

    # 메인 제목
    st.markdown(
        "<h1 style='text-align: center; margin-top: 0;'>"
        "지하철 이용객 데이터 분석</h1>",
        unsafe_allow_html=True
    )

    # 프로젝트 설명
    with st.expander("프로젝트 설명서"):

        st.write(
            "서울시 지하철 역별·호선별 승하차 인원 "
            "데이터를 Open API로 조회하여 분석합니다."
        )

        st.write(
            "사이드바 달력에서 조회할 사용일자를 "
            "선택하면 기본 통계와 상위 이용객 현황을 "
            "확인할 수 있습니다."
        )

        st.write(
            "상위 10개 역·호선의 총승객수 막대그래프와 "
            "승·하차 인원 추이 그래프를 함께 제공합니다."
        )

    st.divider()

    # API 인증키 확인
    if not API_KEY:

        st.error(
            "API 인증키를 찾을 수 없습니다. "
            "Streamlit Secrets 또는 .env 파일의 "
            "seoulkey를 확인해주세요."
        )

        return

    date_str = selected_date.strftime("%Y%m%d")

    # 데이터 불러오기
    with st.spinner("지하철 데이터를 불러오는 중입니다..."):

        subway_df, error_msg = get_subway_data(
            date_str,
            API_KEY
        )

    if subway_df is None or subway_df.empty:

        st.warning(
            error_msg or "분석할 데이터가 없습니다."
        )

        return

    # 데이터 전처리 및 오류 확인
    try:

        subway_df = prepare_data(subway_df)

    except (KeyError, ValueError) as e:

        st.error(f"데이터 처리 오류: {e}")

        return

    missing_count = (
        subway_df.drop(columns="총승객수")
        .isna()
        .sum()
        .sum()
    )

    duplicate_count = subway_df.duplicated().sum()

    # 데이터 기본 정보
    st.subheader("데이터 기본 정보")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "총 수집된 역/노선 수",
        f"{len(subway_df):,} 개"
    )

    col2.metric(
        "결측치",
        f"{missing_count:,} 개"
    )

    col3.metric(
        "중복 데이터",
        f"{duplicate_count:,} 개"
    )

    # 총승객수 통계
    summary = subway_df["총승객수"].agg(
        ["max", "min", "mean"]
    )

    st.subheader("총승객수 통계 분석")

    stat_col1, stat_col2, stat_col3 = st.columns(3)

    stat_col1.metric(
        "최대 승객수",
        f"{summary['max']:,.0f} 명"
    )

    stat_col2.metric(
        "최소 승객수",
        f"{summary['min']:,.0f} 명"
    )

    stat_col3.metric(
        "평균 승객수",
        f"{summary['mean']:,.0f} 명"
    )

    # 이용객 상위 3개 지하철역
    station_ranking = (
        subway_df.groupby("SBWY_STNS_NM")["총승객수"]
        .sum()
        .nlargest(3)
    )

    st.subheader("이용객 상위 3개 지하철역")

    top3_df = pd.DataFrame({
        "순위": [
            f"{rank}위"
            for rank in range(1, len(station_ranking) + 1)
        ],
        "지하철역": station_ranking.index,
        "총승객수(명)": [
            f"{count:,.0f}"
            for count in station_ranking.values
        ]
    })

    st.dataframe(
        top3_df,
        use_container_width=True,
        hide_index=True
    )

    # 이용객 상위 10개 역·호선
    top10 = get_top10(subway_df)

    if top10.empty:

        st.info("그래프를 생성할 데이터가 없습니다.")

        return

    st.subheader("이용객 상위 10개 역·호선 시각화")

    fig = draw_graph(date_str, top10)

    st.pyplot(fig)

    plt.close(fig)

    st.info(
        "README.md 파일에서 더 자세한 프로젝트 설명을 "
        "볼 수 있습니다. (우측 상단에 깃허브 아이콘 클릭)"
    )


if __name__ == "__main__":
    main()
