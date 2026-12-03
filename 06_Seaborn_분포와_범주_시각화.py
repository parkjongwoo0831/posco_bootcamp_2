# ==================================
# 06 단원. Seaborn 기초 - 분포와 범주 시각화
# ==================================
# 교재: 18_01_분포와_범주_시각화
#   PART 1  Seaborn 시작과 분포 - histplot (bins · kde · hue)
#   PART 2  박스플롯과 범주형 비교 - boxplot · countplot · barplot
#
# ★ 교재 데이터 -> 레포 데이터
#   equipment_sensor.csv (300행 7열)  -> 18_열처리.csv (297행 7열)
#     숫자형 온도·압력·진동·전류·습도  -> 소입로온도·제어출력·건조출력·세정기·CP값
#     범주형 설비라인(A·B·C)          -> 라인(주간·야간·특근)
#     범주형 판정(양품·불량)          -> 판정(정상·이상)

import os

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def dp(name):
    """실행 위치가 어디든 data 폴더를 찾아 주는 도우미 (01단원과 같은 함수)"""
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "data", name),
    ):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)


HEAT = dp("18_열처리.csv")


# ==================================
# 0. 왜 Seaborn 인가
# ==================================
# 1초마다 재면 하루 8만 6천 개가 넘는 숫자. 평균·표준편차만 보면
# "서서히 오름", "갑자기 튐" 같은 신호를 놓칩니다. 그림은 그걸 한 번에 보여 줌.
#
# Matplotlib 은 강력하지만 색·축·여러 줄을 손으로 다 써야 함
# Seaborn 은 그 위에 만든 도구
#   ① 함수 하나로 통계 그래프   ② DataFrame 을 그대로 넣음   ③ 분포·박스플롯·heatmap 기본 탑재
#   양품·불량 색 나누기도 hue 한 단어
#
# ★ 협업 패턴 - 오늘 모든 그래프에 똑같이
#   STEP 1 sns.xxx(...)              본체 그리기
#   STEP 2 plt.title / xlabel / ylabel 제목·축 이름 (단위까지)
#   STEP 3 plt.show()                화면에 띄우기


# ==================================
# 1. 환경 준비 - import · set_theme · 한글 폰트
# ==================================
# pd · plt · sns 는 전 세계 공통 별명. 바꾸지 않기
# set_theme 는 그날 작업 맨 처음 한 번만. (context="talk" 이면 발표용 큰 글자)
sns.set_theme(style="whitegrid")
# ★ set_theme 가 글꼴을 기본값으로 되돌리므로 한글 폰트는 그 "뒤"에 지정
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False
# 또는 pip install koreanize-matplotlib 후 import koreanize_matplotlib 한 줄

print("=" * 60)
print("[1] 데이터 구조 확인 - shape · head · columns")
df = pd.read_csv(HEAT, encoding="utf-8-sig")
print("    shape:", df.shape)
print(df.head())
print("    열 이름:", df.columns.tolist())
# 예상: (297, 7)
# ★ 어떤 그래프를 쓸지는 컬럼 유형이 정합니다
#   숫자형 5개 (소입로온도·제어출력·건조출력·세정기·CP값) -> 분포(히스토그램)
#   범주형 2개 (라인·판정)                               -> 개수·평균(countplot·barplot)


# ==================================
# 2. 분포와 histplot
# ==================================
# 분포 = 값들이 어느 구간에 얼마나 모였나. 정상·이상을 가르는 잣대
#   "CP값이 보통 0.45 근처" 를 알아야 0.6 이 나왔을 때 드문 값이라고 판단 가능
#
# 히스토그램 만드는 원리
#   ① 전체 범위를 같은 너비 구간으로 나누기 -> ② 구간별 개수 세기 -> ③ 개수만큼 막대
#
#              히스토그램          막대그래프
#   보는 것    숫자 하나의 분포     떨어진 범주의 크기
#   가로축     연속 구간           독립 범주
#   막대 간격  붙어 있음           떨어져 있음
#
# sns.histplot(data=df, x="컬럼")  data 와 x 두 개면 끝
# ★ x 에는 숫자형만. 컬럼 이름은 따옴표로, df.columns 로 철자 확인하는 습관

print("=" * 60)
print("[2] 실습 1 - 첫 분포 그래프")
sns.histplot(data=df, x="제어출력")
plt.title("제어출력 분포")
plt.xlabel("제어출력(%)")
plt.ylabel("개수")
plt.show()


# ==================================
# 3. bins 와 kde
# ==================================
# bins 에 정답은 없음. 300개 정도면 15~30 이 무난
#   bins=5  뭉뚱그려져 봉우리 위치만 대략
#   bins=20 봉우리와 꼬리가 잘 보임
#   bins=50 띄엄띄엄 빈 구간
# kde=True  막대 위에 부드러운 분포 곡선
#   곡선은 "추정" - 데이터 없는 구간에도 이어질 수 있음. 정확한 개수는 막대로
#   봉우리가 둘이면 서로 다른 두 집단이 섞였을 수 있음

print("=" * 60)
print("[3] 실습 2 - bins·kde 조절")
for b in [10, 20, 40]:
    sns.histplot(data=df, x="제어출력", bins=b, kde=True)
    plt.title(f"제어출력 분포 bins={b}")
    plt.show()


# ==================================
# 4. hue 로 그룹별 분포 겹쳐 보기
# ==================================
# hue="판정" 한 단어로 정상·이상이 다른 색, 범례도 자동
# ★ hue 에는 몇 가지로 딱 나뉘는 범주형만. 온도 같은 연속 숫자를 넣으면 색이 수백 개
# ★ 이상 그룹 분포가 한쪽으로 치우쳐 있으면 그 센서가 고장 신호일 단서
#
# 분포 해석 3가지 체크 - 중심(가장 높은 막대) · 퍼짐(좁으면 안정) · 치우침(긴 꼬리 = 극단값)

print("=" * 60)
print("[4] 실습 3 - 정상·이상 분포 비교")
sns.histplot(data=df, x="소입로온도", hue="판정", kde=True)
plt.title("판정별 소입로온도 분포")
plt.xlabel("소입로온도(℃)")
plt.show()
print("    판정별 소입로온도 평균:", df.groupby("판정")["소입로온도"].mean().round(2).to_dict())
# 예상: 이상 856.88 / 정상 859.53 -> 이상은 정상 봉우리 바깥 양쪽 끝에 흩어짐(저온 쪽이 더 많음)
#   그래서 평균만 보면 "조금 낮다" 정도로만 보임. 분포 그림을 같이 봐야 하는 이유
# ★ 이상은 12개뿐이라 kde 곡선이 납작합니다. 개수가 적은 그룹은 막대로 같이 확인


print("=" * 60)
print("[4-1] 실습 4 - 여러 센서 분포 한눈에")
for col, unit in [("소입로온도", "℃"), ("CP값", "%"), ("제어출력", "%")]:
    sns.histplot(data=df, x=col, bins=20, kde=True)
    plt.title(f"{col} 분포")
    plt.xlabel(f"{col}({unit})")
    plt.show()
    print("    %-6s 가운데 절반 범위: %.3f ~ %.3f" % (col, df[col].quantile(0.25), df[col].quantile(0.75)))


# ==================================
# 5. 박스플롯 - 분포 요약 + 이상치 표시
# ==================================
# 히스토그램은 "어디까지가 정상"인지 딱 자르기 애매. 박스플롯은 그걸 자동으로
#
# 중앙값 = 크기순 줄 세운 가운데 값. 이상치에 안 흔들림
#   2.0 2.1 2.2 2.3 8.0 -> 평균 3.3 / 중앙값 2.2  (중앙값이 더 믿을 만한 대표값)
# Q1 = 25% 지점, Q3 = 75% 지점, IQR = Q3 - Q1 (가운데 절반의 폭)
#
# 박스플롯의 네 부분
#   상자     Q1 ~ Q3. 길면 넓게 퍼짐
#   중앙값선 상자 안 가로선
#   수염     정상 범위 끝 (Q1 - 1.5·IQR ~ Q3 + 1.5·IQR 안의 마지막 값)
#   점       수염 밖 = 이상치. 점검에서 가장 먼저 볼 것
# ★ 03단원에서 손으로 계산한 IQR 과 같은 기준을 자동으로 그려 주는 것
#
# sns.boxplot(data=df, y="숫자컬럼")      한 센서
# sns.boxplot(data=df, x="범주", y="숫자") 그룹별 상자를 나란히
#   histplot 은 x 에 숫자 / 범주별 boxplot 은 x 에 범주 - 헷갈리지 않기
#   결측치는 자동으로 빼고 그림

print("=" * 60)
print("[5] 실습 5 - 단일 센서 박스플롯")
sns.boxplot(data=df, y="CP값")
plt.title("CP값 박스플롯")
plt.ylabel("CP값(%)")
plt.show()

# 그림이 자동으로 계산한 걸 숫자로 검산
v = df["CP값"]
q1, q3 = v.quantile(0.25), v.quantile(0.75)
iqr = q3 - q1
low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
print("    Q1 %.3f / Q3 %.3f / IQR %.3f" % (q1, q3, iqr))
print("    정상 범위 %.3f ~ %.3f / 바깥 %d개" % (low, high, ((v < low) | (v > high)).sum()))
# 예상: Q1 0.449 / Q3 0.451 / IQR 0.002 / 바깥 28개
# ★ CP값은 0.45 근처에 아주 촘촘히 모여 IQR 이 0.002 밖에 안 됩니다.
#   상자가 좁으면 조금만 벗어나도 점이 찍힘 -> 점 개수만 보지 말고 얼마나 멀리 떨어졌는지도 보기


print("=" * 60)
print("[5-1] 실습 6 - 범주별 박스플롯 비교")
sns.boxplot(data=df, x="라인", y="소입로온도")  # 라인별
plt.title("라인별 소입로온도 분포")
plt.show()

sns.boxplot(data=df, x="라인", y="소입로온도", hue="판정")  # 라인 x 판정 교차
plt.title("라인별·판정별 소입로온도 비교")
plt.show()
# ★ 한두 그룹에서만 보이는 차이는 우연일 수 있음
#   모든 라인에서 반복되는 패턴이 믿을 만한 신호
#   hue 까지 넣으면 상자가 많아져 복잡 - 기준이 분명할 때만


# ==================================
# 6. 범주형은 개수 또는 그룹별 평균
# ==================================
# "주간이 야간보다 크다"는 어색 - 범주형엔 분포가 아니라
#   countplot  범주별 개수   x 만         "몇 개인가"
#   barplot    범주별 평균   x 와 y 둘 다  "평균이 얼마인가"
# 생김새가 같은 막대라 결과만 봐선 구분 불가. 코드 쓸 때 의도를 분명히
# barplot 막대 위 가는 세로선 = 오차 범위. 짧을수록 평균이 믿을 만함
#
# ★ palette (색) 쓰는 법 - 0.14 부터 palette 단독은 경고/제거 예정
#   색만 바꾸기      hue=x와 같은 컬럼 + legend=False  (가로축이 이미 이름을 알려 줌)
#   기준으로 색 나누기 hue=다른 컬럼(판정) + 범례 유지

print("=" * 60)
print("[6] 실습 7 - countplot · barplot")
sns.countplot(data=df, x="라인", hue="라인", palette="Set2", legend=False)
plt.title("라인별 데이터 개수")
plt.show()

sns.barplot(data=df, x="라인", y="제어출력", hue="라인", palette="pastel", legend=False)
plt.title("라인별 평균 제어출력")
plt.show()
print("    라인별 개수:", df["라인"].value_counts().to_dict())
print("    라인별 평균 제어출력:", df.groupby("라인")["제어출력"].mean().round(2).to_dict())


print("=" * 60)
print("[6-1] 실습 8 - 라인별 이상 비율 비교")
sns.countplot(data=df, x="라인", hue="판정")
plt.title("라인별 정상·이상 개수")
plt.show()

표 = df.groupby(["라인", "판정"], observed=True).size().unstack(fill_value=0)
print(표)
# 개수만 보면 데이터가 많은 라인이 불리합니다. 비율로 한 번 더
print("    라인별 이상 비율(%):", (표["이상"] / 표.sum(axis=1) * 100).round(1).to_dict())
# 예상: 야간 3/96 · 주간 7/93 · 특근 2/96 -> 이상 비율 주간 7.0% 가 가장 높음
