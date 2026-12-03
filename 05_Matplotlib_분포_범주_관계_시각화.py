# ==================================
# 05 단원. Matplotlib 기초 - 분포·범주·관계 시각화
# ==================================
# 교재: 17_02_분포·범주·관계_시각화
# 04단원 선 그래프가 "흐름"을 보여 줬다면, 오늘은
#   막대 그래프 -> 비교 / 히스토그램 -> 분포 / 산점도 -> 관계
# 그리고 subplot 으로 네 그래프를 한 화면에 모아 리포트로 마무리합니다.
#
# ★ 교재 데이터 -> 레포 데이터
#   설비센서_샘플.csv (설비명·온도·진동·상태·구역) -> 17_열처리.csv (배치·온도·OP값·CP값·상태)
#   secom_샘플.csv (sensor_01·line·result)       -> 17_열처리_공정.csv (소입로온도·라인·result)

import os

import matplotlib.pyplot as plt
import pandas as pd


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


LOT = dp("17_열처리.csv")
PROC = dp("17_열처리_공정.csv")  # 빈 칸이 섞인 파일 (교재의 SECOM 자리)
OUT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "outputs", "05_Matplotlib_분포범주관계"
)
os.makedirs(OUT, exist_ok=True)

plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv(LOT, encoding="utf-8-sig")


# ==================================
# 1. 막대 그래프 - 범주를 비교
# ==================================
# 이어지는 흐름엔 선, 서로 떨어진 항목 비교엔 막대
#   선   예) 시각별 온도
#   막대 예) 배치별 평균 온도, 상태별 개수
#
# plt.bar(항목이름, 높이)   plot 과 같은 방식. 첫 자리에 글자 항목, 둘째 자리에 높이
#   color=[...]   색 목록을 주면 막대마다 다른 색 -> 문제 항목만 빨강으로 강조
#   width=0.5     기본 0.8. 작게 하면 가늘어지고 간격이 넓어짐
# plt.barh(항목, 값)        가로 막대 (h = horizontal). 긴 이름·많은 항목·순위표에 좋음
#                          값이 가로로 늘어나니 단위는 xlabel 에
# plt.xticks(rotation=45)  긴 항목 이름 기울이기 / plt.text() 로 막대 위 값 표시도 가능
#
# ★ 막대 체크리스트
#   세로축은 반드시 0부터  - 중간부터 시작하면 작은 차이가 크게 과장됨 (흔한 왜곡)
#   값 크기 순으로 정렬    - 맨 앞 막대가 가장 문제인 항목
#   항목 수 = 값 수 = 색 수

print("=" * 60)
print("[1] 실습 1 - 막대 그래프 직접 그리기")
평균 = df.groupby("배치")["온도"].mean()
print("    배치별 평균 온도:", 평균.round(2).to_dict())
# 예상: 로트A 858.42 / 로트B 859.81 / 로트C 860.42 (로트C 최고)

plt.bar(평균.index, 평균.values)
plt.title("배치별 평균 온도")
plt.ylabel("온도(℃)")
plt.show()
# ★ 열처리 온도는 850대라 0부터 그리면 세 막대가 거의 같아 보입니다.
#   그게 정직한 그림입니다. 차이가 860 vs 859 수준이라는 뜻이니까요.

# 가장 뜨거운 배치만 빨강으로
색 = ["red" if v == 평균.max() else "blue" for v in 평균.values]
plt.bar(평균.index, 평균.values, color=색, width=0.5)
plt.title("배치별 평균 온도 - 최고 배치 강조")
plt.ylabel("온도(℃)")
plt.show()

plt.barh(평균.index, 평균.values)  # 가로 막대
plt.title("배치별 평균 온도 (가로)")
plt.xlabel("온도(℃)")  # 가로 막대는 단위가 xlabel
plt.show()


print("=" * 60)
print("[1-1] 실습 2 - 범주별 집계 막대 그래프")
# value_counts -> 개수 / groupby().mean() -> 그룹별 평균
상태 = df["상태"].value_counts()
print("    상태별 개수:", 상태.to_dict())
plt.bar(상태.index, 상태.values)
plt.title("상태별 개수")
plt.ylabel("개수")
plt.show()

op = df.groupby("배치")["OP값"].mean()
print("    배치별 평균 OP값:", op.round(2).to_dict())
plt.bar(op.index, op.values)
plt.title("배치별 평균 OP값")
plt.ylabel("OP값(%)")
plt.show()


# ==================================
# 2. 히스토그램 - 분포 확인
# ==================================
# 생김새는 막대랑 비슷해도 목적이 다릅니다.
#   막대       정해진 항목별 크기 비교   입력 2개(항목·값)   가로축 = 항목 이름
#   히스토그램 숫자가 퍼진 모양         입력 1개(숫자 목록) 가로축 = 자동 숫자 구간
#   세로축은 "개수" - 막대가 높다 = 그 구간에 값이 많다
#
# bins = 구간 수. 히스토그램에서 가장 중요한 옵션
#   너무 적으면 세부가 사라지고, 너무 많으면 듬성듬성 빈 구간
#   출발점은 데이터 개수의 √ (100개면 10). 여러 값으로 그려서 늘 보이는 특징만 믿기
#
# ★ 분포 읽기 3단계
#   중심 - 어디 몰렸나 (봉우리, ≈ 평균)        -> 정상 작동 범위
#   퍼짐 - 얼마나 흩어졌나 (≈ 표준편차)        -> 좁으면 관리 양호
#   이상 - 봉우리에서 동떨어진 작은 막대       -> 점검 후보

print("=" * 60)
print("[2] 실습 3 - 히스토그램 직접 그리기")
plt.hist(df["온도"])  # 자동 구간
plt.title("온도 분포 (자동 구간)")
plt.xlabel("온도(℃)")
plt.ylabel("개수")
plt.show()

for b in (5, 20):
    plt.hist(df["온도"], bins=b)
    plt.title(f"온도 분포 bins={b}")
    plt.xlabel("온도(℃)")
    plt.ylabel("개수")
    plt.show()


print("=" * 60)
print("[2-1] 실습 4 - 분포를 평균·표준편차·이상 배치로 해석")
m, s = df["온도"].mean(), df["온도"].std()
print("    평균 %.1f / 표준편차 %.1f" % (m, s))
plt.hist(df["온도"], bins=8)
plt.title("온도 분포")
plt.xlabel("온도(℃)")
plt.ylabel("개수")
plt.show()

# 정상 범위 = 평균 ± 2 표준편차 로 잡아 봅니다 (교재는 78도 같은 고정 기준)
벗어남 = df[(df["온도"] > m + 2 * s) | (df["온도"] < m - 2 * s)]
print("    평균±2σ 밖:", len(벗어남), "개")
print(벗어남[["측정시각", "배치", "온도", "상태"]].to_string(index=False))
# 예상: 평균 859.5 / 표준편차 2.1 / 3개 (로트A 승온 2개 + 로트C 09:30 865.6)
#   ★ 승온 2개는 "온도를 올리는 중"이라 낮은 게 당연 - 이상치라도 이유가 있는 값


# ==================================
# 3. 산점도 - 두 값의 관계
# ==================================
#   선 그래프   값 하나의 변화   plt.plot
#   히스토그램  값 하나의 분포   plt.hist
#   산점도     두 값의 관계     plt.scatter   <- 점만 찍고 잇지 않음
# 순서는 중요하지 않고, 점들의 흩어진 전체 모양을 봅니다.
#
# 옵션  color 점 색 / s 점 크기 / alpha 투명도(0.3이면 겹친 곳이 진해져 밀도가 보임)
#
#   오른쪽 위로 줄지음   양의 관계  함께 커짐
#   오른쪽 아래로 줄지음 음의 관계  하나 크면 하나 작음
#   둥글게 흩어짐        관계 없음
# ★ 상관 ≠ 인과. 아이스크림 판매와 익사 사고가 함께 느는 건 둘 다 여름 때문
#
# plt.axhline(y=값)  가로 기준선(h = horizontal) / plt.axvline(x=값) 세로 기준선

print("=" * 60)
print("[3] 실습 5 - 산점도로 센서 간 관계 분석")
plt.scatter(df["온도"], df["OP값"])
plt.show()

색 = df["상태"].map({"정상": "blue", "승온": "red"})
plt.scatter(df["온도"], df["OP값"], color=색, alpha=0.6)  # 상태별 색
plt.axhline(y=20, color="red", linestyle="--")  # OP값 기준선 (예시 기준)
plt.title("온도와 OP값의 관계 (빨강 = 승온)")
plt.xlabel("온도(℃)")
plt.ylabel("OP값(%)")
plt.show()
print("    온도-OP값 상관계수: %.2f" % df["온도"].corr(df["OP값"]))  # 예상 -0.78
# OP값 = 히터 출력. 온도가 낮으면 출력을 올리고 높으면 내리니 음의 관계가 자연스럽습니다.


print("=" * 60)
print("[3-1] 실습 6 - 두 변수 관계 자유 분석")
plt.scatter(df["온도"], df["CP값"], alpha=0.6)
plt.title("온도와 CP값의 관계")
plt.xlabel("온도(℃)")
plt.ylabel("CP값(%)")
plt.show()
print("    온도-CP값 상관계수: %.2f" % df["온도"].corr(df["CP값"]))  # 예상 0.02 - 관계 없음

# ★ 어떤 그래프를 쓸까 - 데이터 생김새가 아니라 "무엇을 알고 싶은가"
#   시간 변화 -> 선 / 항목 비교 -> 막대 / 값의 분포 -> 히스토그램 / 두 값 관계 -> 산점도


# ==================================
# 4. 시각화 리포트 - subplot
# ==================================
# plt.subplot(행, 열, 칸번호)  칸 번호는 1부터, 책 읽는 순서(왼->오, 위->아래)
#   plt.title()        칸마다 제목 (칸을 고른 뒤 호출)
#   plt.suptitle()     전체 제목 (sup = 전체)
#   plt.tight_layout() 칸 겹침 정리. show/savefig 직전 습관처럼
#
# ★ 리포트 흐름 - 큰 그림에서 세부로
#   전체 현황(막대) -> 분포(히스토그램) -> 관계(산점도) -> 결론 한두 문장
# ★ 전처리 검증 파이프라인
#   read_csv -> info(구조) -> 결측·이상치 처리 -> 전후를 그래프로 확인 -> 리포트

print("=" * 60)
print("[4] 실습 7 - 공정 데이터 불러오기와 기초 확인")
proc = pd.read_csv(PROC, encoding="utf-8-sig")
print("    shape:", proc.shape, "/ 결측 합계:", int(proc.isna().sum().sum()))
proc2 = proc.fillna(proc.mean(numeric_only=True))  # 숫자 열만 평균으로 채우기
print("    처리 후 결측:", int(proc2.isna().sum().sum()))
# 예상: (120, 8) / 25 -> 0


print("=" * 60)
print("[4-1] 실습 8 - 2x2 시각화 리포트 완성과 저장")
plt.figure(figsize=(12, 8))

plt.subplot(2, 2, 1)
plt.hist(proc2["소입로온도1존"], bins=15)
plt.title("소입로온도 1존 분포")

plt.subplot(2, 2, 2)
vc = proc2["라인"].value_counts()
plt.bar(vc.index, vc.values)
plt.title("라인별 개수")

plt.subplot(2, 2, 3)
plt.scatter(proc2["소입로온도1존"], proc2["OP값"], alpha=0.5)
plt.title("1존 온도 vs OP값")

plt.subplot(2, 2, 4)
rc = proc2["result"].value_counts()
plt.bar(rc.index, rc.values, color=["blue", "red"])
plt.title("판정 결과")

plt.suptitle("열처리 공정 시각화 리포트")
plt.tight_layout()
save = os.path.join(OUT, "시각화리포트.png")
plt.savefig(save, dpi=150)
plt.show()
print("    저장됨:", os.path.exists(save), "->", save)
