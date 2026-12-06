# subway
subway information
[README.md](https://github.com/user-attachments/files/35936198/README.md)
# 🚇 서울시 지하철 이용객 데이터 분석 대시보드

서울 열린데이터광장의 **서울시 지하철호선별 역별 승하차 인원 정보 Open API**를 활용하여, 선택한 날짜의 지하철 이용객 현황을 분석하고 시각화하는 Streamlit 기반 웹 대시보드입니다.

---

## ✨ 주요 기능

1. **날짜별 데이터 조회**
   - 사이드바 달력에서 조회하고자 하는 사용일자(당월 1일 ~ 오늘)를 선택할 수 있습니다.
2. **데이터 품질 및 기본 정보 요약**
   - 수집된 총 역/노선 수, 결측치 개수, 중복 데이터 개수를 한눈에 확인할 수 있습니다.
3. **총승객수 통계 분석**
   - 선택한 날짜 기준 전체 역·노선의 최대, 최소, 평균 승객수를 요약 지표(Metric)로 제공합니다.
4. **이용객 상위 3개 지하철역 랭킹**
   - 노선 구분 없이 역별 총승객수를 합산하여 상위 3개 지하철역 순위를 표로 보여줍니다.
5. **상위 10개 역·호선 복합 시각화**
   - 총승객수 기준 상위 10개 역·호선의 **총승객수(막대그래프)**와 **승차·하차 인원(이중 축 선 그래프)**을 함께 시각화합니다.

---

## 🛠 기술 스택

- **Language:** Python 3.8+
- **Web Framework:** Streamlit
- **Data Processing:** Pandas
- **Visualization:** Matplotlib
- **API & Environment:** Requests, python-dotenv

---

## 📁 프로젝트 구조

```text
├── subwayapp.py        # 메인 Streamlit 애플리케이션 코드
├── requirements.txt    # 프로젝트 의존성 패키지 목록
├── .env                # API 인증키 보관 파일 (Git 업로드 제외)
└── README.md           # 프로젝트 설명서
```

---

## 🚀 설치 및 실행 방법

### 1. 저장소 클론 및 이동
```bash
git clone <저장소-URL>
cd <프로젝트-폴더명>
```

### 2. 필요한 라이브러리 설치
```bash
pip install -r requirements.txt
```

### 3. 환경 변수(`.env`) 설정
프로젝트 루트 경로에 `.env` 파일을 생성하고, 서울 열린데이터광장에서 발급받은 API 인증키를 입력합니다.
```env
seoulkey=발급받은_API_인증키
```
> ⚠️ **주의:** API 인증키가 외부에 노출되지 않도록 `.gitignore` 파일에 `.env`를 반드시 추가하세요.

### 4. 애플리케이션 실행
```bash
streamlit run subwayapp.py
```

---

## 📊 데이터 출처

- **제공 기관:** 서울 열린데이터광장
- **서비스명:** 서울시 지하철호선별 역별 승하차 인원 정보 (`CardSubwayStatsNew`)

---

## 💡 참고 사항

- **한글 폰트 설정:** 운영체제(Windows: 맑은 고딕, macOS: AppleGothic, Linux: NanumGothic)에 맞게 그래프 폰트가 자동 설정됩니다. Linux 서버나 Streamlit Community Cloud에 배포할 경우 `packages.txt` 파일에 `fonts-nanum`을 추가하면 한글 깨짐을 방지할 수 있습니다.
- **데이터 갱신 주기:** 서울시 Open API 특성상 당일 또는 최근 며칠간의 데이터는 아직 집계되지 않아 조회되지 않을 수 있습니다.
