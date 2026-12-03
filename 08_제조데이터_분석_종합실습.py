# ==================================
# 08 단원. 제조 데이터 분석 종합 실습
# ==================================
# 교재: 19_01_제조_데이터_분석_종합_실습
# 새 문법은 없습니다. 따로 배운 도구(Pandas · 결측·이상치 · 그래프)를 한 줄로 꿰는 날
#   "열고, 살피고, 닦고, 재고, 그리고, 적는다"
#
#   PART 1  분석 워크플로우 7단계
#   PART 2  전처리 - 결측·이상치·중복 (공정 데이터)
#   PART 3  통계·상관·시각화·리포트
#   PART 4  새 데이터에 같은 흐름 반복 (AI4I 밀링머신)
#
# ★ 교재 데이터 -> 레포 데이터
#   secom_샘플.csv (302행 22열, 판정 -1/1)  -> 19_열처리_공정.csv (302행 22열, 판정 -1/1)
#   ai4i_샘플.csv  (800행 8열)              -> 19_ai4i_샘플.csv (같음)
# 결과물 두 개: ① 정제 데이터셋  ② 분석 리포트 (개요·전처리·발견·결론)

import os

import matplotlib.pyplot as plt
import numpy as np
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


PROC = dp("19_열처리_공정.csv")
AI4I = dp("19_ai4i_샘플.csv")
OUT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "outputs", "08_종합실습"
)
os.makedirs(OUT, exist_ok=True)
CLEAN = os.path.join(OUT, "공정_정제완료.csv")  # 원본 data 폴더는 건드리지 않음

sns.set_theme(style="whitegrid")
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False


# ==================================
# 1. 분석 워크플로우 7단계
# ==================================
#   STEP 1 불러오기     pd.read_csv()
#   STEP 2 구조 파악    shape · info()
#   STEP 3 결측 처리    fillna · drop        <- 안 하면 평균이 왜곡되거나 계산이 막힘
#   STEP 4 이상치·중복  IQR · duplicated     <- 두면 그래프가 찌그러져 패턴이 가려짐
#   STEP 5 통계·상관    describe · corr
#   STEP 6 시각화       histplot · heatmap
#   STEP 7 리포트       발견을 남이 이해할 말로
# ★ 앞 단계 결과 위에서만 뒤 단계가 제대로 돌아감. 그래서 순서가 굳어진 것
#   통계를 보다 이상하면 전처리로 돌아가도 됨 (한 방향만은 아님)
#   분석의 80%는 청소 - 전처리가 시간의 절반 이상
#
# ★ 첫 점검 5가지 - 어떤 데이터든 첫 5분
#   크기 df.shape / 자료형 df.info() / 결측 df.isna().sum()
#   이상치 df.describe() 의 min·max / 중복 df.duplicated().sum()
#
# 공정 데이터 배경
#   각 행 = 제품 하나 / 각 열 = 센서 하나 / 판정 -1 통과, 1 불량
#   불균형 - 불량은 아주 일부. 적은 그룹의 평균은 우연에 크게 흔들림
#   결측   - 센서가 측정을 놓친 시점
#   이상치 - 센서 오작동일 수도, 진짜 공정 문제 신호일 수도


# ==================================
# 2. 실습 1 - 불러오기와 구조 진단
# ==================================
print("=" * 60)
print("[2] 실습 1 - 공정 데이터 불러오기와 구조 진단")
df = pd.read_csv(PROC, encoding="utf-8-sig")
print("    shape:", df.shape)
print(df.head())
df.info()
print("    판정 개수:", df["판정"].value_counts().to_dict())
# 예상: (302, 22) / -1(통과) 282 · 1(불량) 20


# ==================================
# 3. 실습 2 - 요약 통계로 품질 진단
# ==================================
# describe 의 count 가 전체 행 수(302)보다 작으면 그 열에 결측이 있다는 뜻
print("=" * 60)
print("[3] 실습 2 - 요약 통계로 품질 진단")
print(df.describe().round(2))
print(df.describe().loc["count"])
ratio = (df.isna().sum() / len(df) * 100).round(1)
print("    결측 비율 높은 순:")
print(ratio.sort_values(ascending=False).head())
# 예상: sensor_12 40.4 / sensor_06 39.7 / sensor_18 39.7 -> 30% 초과 세 개


# ==================================
# 4. 결측 - 지울까 채울까
# ==================================
# 기준은 결측 비율
#   많이 비었다(30% 초과) -> 정보가 거의 없음 -> 열을 통째로 drop
#   일부만 비었다         -> 채워서 살리기 -> 중앙값 (평균보다 이상치에 덜 흔들림)
# ★ 30% 는 법칙이 아니라 처음 배울 때 쓰는 기준점

print("=" * 60)
print("[4] 실습 3 - 결측 처리 적용과 검증")
drop_cols = ratio[ratio > 30].index.tolist()
print("    30% 초과 제거:", drop_cols)
df_clean = df.drop(columns=drop_cols)
df_clean = df_clean.fillna(df_clean.median(numeric_only=True))
print("    남은 결측:", int(df_clean.isna().sum().sum()))
print("    열 수:", df.shape[1], "->", df_clean.shape[1])
# 예상: ['sensor_06', 'sensor_12', 'sensor_18'] 제거 / 결측 0 / 22 -> 19


# ==================================
# 5. 이상치 - 오류인가 신호인가
# ==================================
# 이상치를 보면 바로 지우지 말고 먼저 판단
#              측정 오류          진짜 신호
#   원인       센서 오작동         설비 이상
#   처리       제거·보정           보존·주목
#   예         접촉 불량 스파이크   고장 직전 진동 급증
# ★ 예지보전에서는 이상치가 곧 고장 신호인 경우가 많음. 판단 없이 지우면 그 신호가 사라짐
#   그래서 여기서는 "세기만" 하고 지우지 않습니다. 지우는 건 중복만.

print("=" * 60)
print("[5] 실습 4 - IQR 이상치 탐색과 정제 완료")
v = df_clean["sensor_09"]
Q1, Q3 = v.quantile(0.25), v.quantile(0.75)
IQR = Q3 - Q1
low, high = Q1 - 1.5 * IQR, Q3 + 1.5 * IQR
far = (v < low) | (v > high)
print("    sensor_09 정상 범위 %.1f ~ %.1f / 바깥 %d개" % (low, high, int(far.sum())))
print("    그 바깥 값 중 불량(판정 1): %d개 / 전체 불량 %d개"
      % (int((df_clean.loc[far, "판정"] == 1).sum()), int((df_clean["판정"] == 1).sum())))
# 예상: 바깥 41개 / 불량 20개 중 20개가 전부 이 안에 있음
# ★ 이 이상치를 "나쁜 값"이라고 지웠다면 불량 신호를 통째로 버린 셈
#   (sensor_03 은 바깥이 0개 - 센서마다 다르니 하나만 보고 결론 내지 않기)

df_final = df_clean.drop_duplicates()
print("    중복 제거:", len(df_clean), "->", len(df_final))
df_final.to_csv(CLEAN, index=False, encoding="utf-8-sig")
print("    저장됨:", os.path.exists(CLEAN), "->", CLEAN)


# ==================================
# 6. 통계 - 데이터 성격 읽기
# ==================================
# 평균과 중앙값이 비슷하면 고른 분포, 크게 다르면 한쪽으로 치우친 분포
# groupby 로 판정별 평균·표준편차를 비교하면 불량 그룹이 어디서 다른지 보임

print("=" * 60)
print("[6] 실습 5 - 기초·그룹 통계")
df = pd.read_csv(CLEAN, encoding="utf-8-sig")
s = df["sensor_01"]
print("    sensor_01 평균 %.2f / 중앙값 %.2f / 표준편차 %.2f" % (s.mean(), s.median(), s.std()))
print(df.groupby("판정")["sensor_01"].agg(["mean", "std"]).round(2))
# 예상: 평균 75.54 / 중앙값 79.15 -> 평균이 더 작음 = 낮은 쪽 꼬리가 긴 분포
#   판정별 평균 -1: 75.00 / 1: 83.11 (불량은 20개뿐이라 우연에 흔들릴 수 있음)


# ==================================
# 7. 상관 분석 - 상관은 인과가 아니다
# ==================================
# 함께 움직인다고 한쪽이 원인은 아님 (아이스크림과 익사 - 둘 다 여름 때문)
# 강한 상관은 흥미로운 단서. 원인은 추가 실험·현장 지식으로 따로 확인

print("=" * 60)
print("[7] 실습 6 - 판정과 관련 큰 센서 찾기")
num_cols = df.select_dtypes(include=np.number).columns
corr = df[num_cols].corr()
top = corr["판정"].abs().sort_values(ascending=False)
print(top.head(6).round(3))
# 예상: 판정 1.0 / sensor_09 0.330 / sensor_10 0.133 / sensor_03 0.118 ...


# ==================================
# 8. 시각화 - 목적에 맞는 차트
# ==================================
#   값의 분포 -> histplot / 이상치 범위 -> boxplot / 두 값 관계 -> scatterplot / 여러 상관 -> heatmap
# ★ 예쁜 그래프보다 맞는 그래프. 잘못 고르면 패턴을 오히려 가림

print("=" * 60)
print("[8] 실습 7 - 분포·이상치·상관 시각화")
sns.histplot(data=df, x="sensor_09", hue="판정")
plt.title("sensor_09 분포 (판정별)")
plt.show()

sns.boxplot(x=df["sensor_09"])
plt.title("sensor_09 이상치")
plt.show()

plt.figure(figsize=(10, 8))
sns.heatmap(df[num_cols].corr(), cmap="coolwarm", center=0)
plt.title("센서 상관 heatmap")
save = os.path.join(OUT, "공정_상관_heatmap.png")
plt.savefig(save, dpi=150, bbox_inches="tight")
plt.show()


# ==================================
# 9. 분석 리포트 - 개요 · 전처리 · 발견 · 결론
# ==================================
#   1 개요   데이터 크기와 분석 목적
#   2 전처리 무엇을 얼마나 왜 처리했는지 (근거가 가장 중요)
#   3 발견   통계·시각화로 찾은 사실 - 센서 이름과 숫자로 구체적으로
#   4 결론   ★ 좋은 결론 = 데이터 사실 + 다음 행동
#            사실만 나열하면 보고서, 행동을 가리켜야 제안

print("=" * 60)
print("[9] 공정 데이터 분석 리포트")
best = top.index[1]  # 0번은 판정 자기 자신(1.0)
print("    1. 개요   열처리 공정 센서 %d행 · 원본 22열, 판정(-1 통과 / 1 불량)" % len(df))
print("    2. 전처리 결측 30%% 초과 %d열 제거 -> 나머지 중앙값 대체 -> 중복 제거" % len(drop_cols))
print("    3. 발견   판정과 상관 절댓값 1위 %s (%.3f), 불량 20개 전부가 %s IQR 바깥" % (best, corr.loc[best, "판정"], best))
print("    4. 결론   %s 를 우선 점검 대상으로 - 불량 시점의 값 변화를 일 단위로 모니터링" % best)


# ==================================
# 10. 새 데이터에 같은 흐름 반복 - AI4I
# ==================================
# 한 번은 우연일 수 있어도 두 번 하면 흐름이 내 것이 됨
# 뼈대(7단계)는 같고, 데이터 성격에 따라 단계별 비중만 달라짐
#
#              공정 데이터          AI4I
#   설비       열처리 공정          밀링머신 (금속 깎는 공작기계)
#   열 수      많음 (22)            적음 (8)
#   결측       많음                 거의 없음  -> 전처리 가볍게
#   그룹 기준  판정 (통과/불량)     제품타입 (L/M/H) -> 그룹 비교 풍부하게
#   열 이름    sensor_01 같은 번호   공구마모·토크 -> 해석이 쉬움
# 고장여부는 0/1 이라 평균이 곧 고장 비율

print("=" * 60)
print("[10] 실습 8 - AI4I 에 같은 흐름 반복")
ai = pd.read_csv(AI4I, encoding="utf-8-sig")
print("    shape:", ai.shape, "/ 결측:", int(ai.isna().sum().sum()), "/ 중복:", int(ai.duplicated().sum()))
print("    제품타입:", ai["제품타입"].value_counts().to_dict())
print("    타입별 고장 비율:", ai.groupby("제품타입")["고장여부"].mean().round(3).to_dict())

nc = ai.select_dtypes(include=np.number).columns.drop("UID")  # UID 는 번호일 뿐이라 뺌
ai_corr = ai[nc].corr()["고장여부"].abs().sort_values(ascending=False)
print("    고장여부와 상관 큰 순:")
print(ai_corr.round(3).head(4))
# 예상: (800, 8) / 결측 0 / L 410 · M 229 · H 161
#   타입별 고장률 H 0.075 > M 0.061 > L 0.054 / 상관 1위 공구마모_min 0.220, 다음 토크_Nm 0.093

# 전처리 - 결측이 없으니 IQR 과 중복 위주. 지우지 말고 고장과 관련 있는지 먼저 보기
t = ai["토크_Nm"]
q1, q3 = t.quantile(0.25), t.quantile(0.75)
lo, hi = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
far = (t < lo) | (t > hi)
print("    토크 이상치 %d개 / 그중 고장 %d개 (전체 고장률 %.1f%%, 이상치 고장률 %.1f%%)"
      % (far.sum(), ai.loc[far, "고장여부"].sum(), ai["고장여부"].mean() * 100, ai.loc[far, "고장여부"].mean() * 100))

plt.figure(figsize=(7, 5))
sns.heatmap(ai[nc].corr(), annot=True, fmt=".2f", cmap="coolwarm", center=0)  # 열이 적어 숫자까지
plt.title("AI4I 측정값 상관")
plt.savefig(os.path.join(OUT, "AI4I_상관_heatmap.png"), dpi=150, bbox_inches="tight")
plt.show()

print("=" * 60)
print("[10-1] AI4I 분석 리포트")
print("    1. 개요   밀링머신 %d행 %d열, 제품타입 L/M/H, 고장여부 0/1" % ai.shape)
print("    2. 전처리 결측 0 · 중복 0 -> 토크 IQR 이상치 %d개는 고장 %d개라 측정 범위 끝값으로 보고 보존"
      % (far.sum(), ai.loc[far, "고장여부"].sum()))
print("    3. 발견   고장과 상관 1위 %s (%.3f), 제품타입별 고장률 차이" % (ai_corr.index[1], ai_corr.iloc[1]))
print("    4. 결론   공구마모가 일정 수준을 넘으면 교체하도록 점검 주기 설정")


# ==================================
# 11. 두 데이터, 무엇이 같고 달랐나
# ==================================
#   항목     같았던 것       달랐던 것
#   흐름     7단계 동일      -
#   전처리   절차 동일       결측 비중
#   그룹     비교 방식 동일  판정 vs 제품타입
#   리포트   4단 구조 동일   담긴 내용
# ★ 뼈대는 같고 살만 달라짐. 이제 어떤 데이터를 만나도 이 흐름부터 떠올리기
