# ==================================
# 07 단원. Seaborn 기초 - 관계 분석과 시각화 리포트
# ==================================
# 교재: 18_02_관계분석과_시각화리포트
#   PART 1  산점도로 관계 보기 - scatterplot (alpha · hue)
#   PART 2  상관관계와 heatmap - corr · annot · cmap · center
#   PART 3  시각화 리포트 - subplots · savefig · 발견을 문장으로
#
# ★ 데이터는 06단원과 같은 18_열처리.csv (297행 7열)
#   교재 온도·전류·진동·압력 -> 소입로온도·제어출력·건조출력·CP값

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
OUT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "outputs", "07_Seaborn_관계리포트"
)
os.makedirs(OUT, exist_ok=True)

sns.set_theme(style="whitegrid")
plt.rcParams["font.family"] = "Malgun Gothic"  # set_theme 뒤에 지정
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv(HEAT, encoding="utf-8-sig")


# ==================================
# 1. 두 변수의 관계 - 단변량에서 이변량으로
# ==================================
# 지금까지는 온도면 온도, 출력이면 출력 - 하나씩(단변량) 봤습니다.
# 오늘은 둘을 함께(이변량): "온도가 오르면 출력도 같이 움직이나?"
#
# 관계를 알면
#   ① 한 센서로 다른 센서를 짐작 (키-몸무게처럼)
#   ② 평소 함께 움직이던 값이 따로 놀기 시작하면 그 자체가 이상 신호
#   ③ 어떤 조건이 겹칠 때 불량이 잘 나는지 찾는 출발점
#
# 산점도 = 측정값 하나를 점 하나로. (온도 860, 출력 80) -> 그 좌표에 점
#   점 하나가 아니라 점들이 만드는 전체 모양을 읽음
#   ↗ 양의 관계 / ●●● 관계 없음 / ↘ 음의 관계

# ==================================
# 2. scatterplot
# ==================================
# sns.scatterplot(data=df, x="숫자", y="숫자")  x, y 둘 다 숫자형
#   관행: 원인이 될 변수 -> x, 결과가 될 변수 -> y  (바꿔도 관계는 같음)
#   alpha=0.5  점이 겹치면 반투명 -> 몰린 곳이 진하게 보임
# ★ 범주형(라인)은 x·y 가 아니라 hue 자리에. x 에 넣으면 세로줄 몇 개로만 늘어섬

print("=" * 60)
print("[2] 실습 1 - 산점도로 두 변수 관계 보기")
sns.scatterplot(data=df, x="소입로온도", y="제어출력", alpha=0.5)
plt.title("소입로온도와 제어출력의 관계")
plt.xlabel("소입로온도(℃)")
plt.ylabel("제어출력(%)")
plt.show()
# 온도가 낮으면 히터 출력을 올리고, 높으면 내림 -> 오른쪽 아래로 내려가는 음의 관계


# hue="판정" 을 주면 점마다 정상·이상 색이 갈림
# ★ 이상이 한 구석에 몰리면 그 영역 = 위험 구간. 센서값이 그 영역에 들어가면 미리 경고
print("=" * 60)
print("[2-1] 실습 2 - 판정별 산점도 패턴")
sns.scatterplot(data=df, x="소입로온도", y="제어출력", hue="판정")
plt.title("판정별 소입로온도-제어출력 관계")
plt.show()
이상 = df[df["판정"] == "이상"]
print("    이상 %d개의 소입로온도 범위: %.1f ~ %.1f" % (len(이상), 이상["소입로온도"].min(), 이상["소입로온도"].max()))
print("    정상의 소입로온도 가운데 절반: %.1f ~ %.1f" % tuple(df[df["판정"] == "정상"]["소입로온도"].quantile([0.25, 0.75])))
# 예상: 이상 12개 851.4 ~ 869.3 / 정상 가운데 절반 858.9 ~ 860.2
# ★ 그림에서 이상 점은 두 구석에 몰립니다
#   왼쪽 위  - 출력 100%(최대)인데도 온도가 낮음  -> 히터가 다 써도 못 따라감
#   오른쪽 아래 - 출력 0% 근처인데도 온도가 높음   -> 꺼도 온도가 안 내려감
#   즉 "제어가 한계에 붙어 버린 영역"이 위험 구간

# ★ 관계의 강도도 함께 읽기
#   점들이 한 줄로 빽빽 = 강한 관계 / 넓게 퍼짐 = 약한 관계


# ==================================
# 3. 상관계수와 상관행렬
# ==================================
# 상관계수 = 두 변수 관계를 -1 ~ +1 숫자 하나로
#   부호 = 방향 (+ 같이 오름 / - 반대로)
#   크기 = 강도 (1에 가까울수록 강함, 0에 가까울수록 약함)
#   기준 |r| 0.7 이상 강함 / 0.4~0.7 중간 / 0.2~0.4 약함
# ★ 상관이 높아도 원인이라는 뜻은 아님
#
# df.corr(numeric_only=True)  숫자 열끼리 모든 쌍을 한 번에 -> 상관행렬
#   numeric_only=True 가 글자 열(라인·판정)을 자동으로 뺌
#   대각선은 항상 1 (자기 자신), 위아래 대칭 -> 절반만 봐도 됨

print("=" * 60)
print("[3] 상관행렬")
corr = df.corr(numeric_only=True)
print(corr.round(2))


# ==================================
# 4. heatmap - 상관행렬을 색으로
# ==================================
# 변수 10개면 100칸. 숫자로는 비교가 안 되니 색칠 -> heatmap(열 지도)
#   진한 빨강 = 강한 양 / 흰색 = 관계 약함 / 진한 파랑 = 강한 음
#
# sns.heatmap(corr)  ★ 원본 df 가 아니라 corr 결과를 넣는 것 - 가장 헷갈리는 부분
# 완성형 한 세트
#   annot=True       칸마다 숫자
#   fmt=".2f"        소수 둘째 자리 (없으면 0.51234 처럼 길게)
#   cmap="coolwarm"  빨강 양 · 파랑 음
#   center=0         0을 색의 가운데(흰색)로. 빠지면 약한 음도 진하게 보여 오해
# 변수가 많으면 figsize 를 (8,6) (10,8) 로 키우기

print("=" * 60)
print("[4] 실습 3 - 센서 상관관계 heatmap")
plt.figure(figsize=(8, 6))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0)
plt.title("센서 상관관계")
plt.show()

for a, b in [("소입로온도", "제어출력"), ("소입로온도", "CP값"), ("제어출력", "건조출력")]:
    print(f"    {a}-{b}: {df[a].corr(df[b]):.2f}")
# 예상: -0.74 (강한 음) / -0.03 / 0.09 -> 나머지 쌍은 거의 관계 없음

# ★ 그래프 고르는 치트시트 - ① 무엇을 보려나 ② 숫자형인가 범주형인가
#   분포 모양      숫자 1개  histplot
#   요약·이상치    숫자 1개  boxplot
#   범주별 개수    범주      countplot
#   범주별 평균    범주+숫자 barplot
#   두 변수 관계   숫자 2개  scatterplot
#   여러 변수 관계 숫자 여럿 heatmap


# ==================================
# 5. 시각화 리포트
# ==================================
# EDA(탐색적 데이터 분석) = 그래프로 분포·이상치·관계를 훑어 패턴 찾기
# 시각화 리포트 = 그중 발견을 담은 그래프만 골라 정리한 보고서
#   ★ 좋은 리포트는 그래프 수가 아니라 메시지가 분명한 것
#
# 구성 순서 - 큰 그림에서 점점 자세히
#   STEP 1 전체 파악  countplot
#   STEP 2 한 변수씩  histplot · boxplot
#   STEP 3 범주별 비교 boxplot(hue) · barplot
#   STEP 4 변수 관계  scatterplot · heatmap
#
# 여러 그래프 한 화면 - subplots 로 칸을 만들고 ax= 로 자리 지정
#   fig, axes = plt.subplots(행, 열, figsize=(...))
#   sns.xxx(..., ax=axes[0])   ★ ax 를 안 주면 전부 마지막 칸에 겹침
#   칸 제목 axes[0].set_title()  /  전체 제목 fig.suptitle()
#   plt.tight_layout()  빼면 제목끼리 겹침
#
# 저장 - plt.savefig("파일.png", dpi=150, bbox_inches="tight")  ★ show 보다 먼저
#   png 리포트용(글자 또렷) / jpg 용량 작음 / pdf 인쇄용(벡터)
#   dpi 150~300 선명도, bbox_inches="tight" 여백 자르기

print("=" * 60)
print("[5] 실습 4 - 종합 리포트: 개수·분포·박스플롯")
fig, axes = plt.subplots(1, 3, figsize=(15, 4))
sns.countplot(data=df, x="라인", hue="라인", palette="Set2", legend=False, ax=axes[0])
sns.histplot(data=df, x="소입로온도", bins=20, kde=True, ax=axes[1])
sns.boxplot(data=df, y="건조출력", ax=axes[2])
axes[0].set_title("라인별 개수")
axes[1].set_title("소입로온도 분포")
axes[2].set_title("건조출력 박스플롯")
plt.tight_layout()
plt.show()


print("=" * 60)
print("[5-1] 실습 5 - 종합 리포트: 산점도·heatmap")
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
sns.scatterplot(data=df, x="소입로온도", y="제어출력", hue="판정", ax=axes[0])
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=axes[1])
axes[0].set_title("판정별 온도-제어출력")
axes[1].set_title("센서 상관관계")
plt.tight_layout()
plt.show()


print("=" * 60)
print("[5-2] 실습 6 - 2x2 리포트 통합·저장")
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
sns.histplot(data=df, x="소입로온도", bins=20, kde=True, ax=axes[0][0])
sns.boxplot(data=df, x="라인", y="소입로온도", ax=axes[0][1])
sns.scatterplot(data=df, x="소입로온도", y="제어출력", hue="판정", ax=axes[1][0])
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=axes[1][1])
axes[0][0].set_title("소입로온도 분포 - 정상 범위 확인")
axes[0][1].set_title("라인별 소입로온도")
axes[1][0].set_title("판정별 온도-제어출력 - 위험 영역")
axes[1][1].set_title("센서 상관관계")
fig.suptitle("열처리 공정 시각화 리포트")
plt.tight_layout()
save = os.path.join(OUT, "시각화_리포트.png")
plt.savefig(save, dpi=150, bbox_inches="tight")  # show 보다 먼저
plt.show()
print("    저장됨:", os.path.exists(save), "->", save)


# ==================================
# 6. 발견을 문장으로 - 사실 -> 의미 -> 행동
# ==================================
# 그래프만 있는 리포트는 반쪽. 각 그래프에서 알아낸 걸 글로 적어야 리포트
#   사실  그래프에서 직접 보이는 것    "이상 판정은 제어출력이 0% 또는 100%에 붙은 구간에 몰림"
#   의미  그 사실의 해석               "제어가 한계에 닿아 온도를 못 맞춘 상태일 수 있음"
#   행동  다음에 할 일                 "제어출력이 한계에 붙으면 경보, 해당 시점 우선 점검"
#
# ★ 단정하지 않기 - 그래프가 보여 준 것만
#   ✗ "온도가 출력의 원인이다"     ✓ "온도와 출력은 반대로 움직이는 경향"
#   ✗ "이 설비는 고장이다"         ✓ "이 측정값이 정상 범위 밖"
#   ✗ "출력 한계는 반드시 이상을 만든다" ✓ "출력 한계 영역에 이상이 몰림"
#
# ★ 보는 사람에 따라 고르는 그래프도 다름
#   설비 담당자 -> boxplot 이상치, 산점도 위험 영역
#   경영진     -> barplot 라인별 평균, countplot 비율

print("=" * 60)
print("[6] 리포트 문장 예시 (이 데이터 숫자로)")
r = df["소입로온도"].corr(df["제어출력"])
g = df.groupby("판정")["소입로온도"].mean()
print("    사실: 소입로온도와 제어출력의 상관 %.2f, 이상 평균 온도 %.1f vs 정상 %.1f" % (r, g["이상"], g["정상"]))
한계 = 이상[(이상["제어출력"] >= 95) | (이상["제어출력"] <= 5)]
print("          이상 %d개 중 %d개가 제어출력 0~5%% 또는 95~100%%" % (len(이상), len(한계)))
print("    의미: 온도가 낮으면 출력을 올리는 제어인데, 이상은 출력이 한계에 붙은 구간에 몰림")
print("    행동: 제어출력이 한계에 붙으면 경보를 띄우고 해당 시점을 우선 점검")
