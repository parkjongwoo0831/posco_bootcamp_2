# =====================================================================
#  08단원 실습 모음
# =====================================================================
#  08_제조데이터_분석_종합실습.py 의 7단계를 처음부터 끝까지 한 번 더 밟습니다.
#  "열고, 살피고, 닦고, 재고, 그리고, 적는다" — 새 도구는 없습니다.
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


PROC = dp("19_열처리_공정.csv")  # 파일 경로만 적어 뒀습니다. 읽는 건 실습 1 입니다
AI4I = dp("19_ai4i_샘플.csv")  # 실습 7 에서 씁니다
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs", "실습_08")
os.makedirs(OUT, exist_ok=True)
CLEAN = os.path.join(OUT, "공정_정제완료.csv")  # 원본 data 폴더는 건드리지 않습니다

sns.set_theme(style="whitegrid")  # ★ 글꼴보다 먼저. 나중에 부르면 글꼴이 덮여 한글이 깨집니다
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

# ★ 열 이름을 외우지 마세요. 아래 표를 보고 쓰면 됩니다.
#   [공정 데이터 19_열처리_공정.csv]  302행 22열
#    측정시각(글자)   sensor_01 ~ sensor_20 (센서 20개, 소수)   판정 (-1 통과 / 1 불량)
#    ★ 센서 이름이 번호뿐입니다. 무엇을 재는 센서인지, 단위가 무엇인지는 파일에 없습니다.
#   [AI4I 19_ai4i_샘플.csv]  800행 8열 — 밀링머신
#    UID(번호일 뿐)   제품타입(L/M/H)   공기온도_K   공정온도_K
#    회전속도_rpm   토크_Nm   공구마모_min   고장여부(0 정상 / 1 고장)
#
# ★ 변수 이름은 아래대로 쓰세요. 뒤 실습이 앞 실습의 변수를 그대로 씁니다.
#    df        원본 공정 표 302행 22열          ratio     열별 결측 비율(%)
#    drop_cols 결측 30% 초과 열 이름 목록        df_clean  열 지우고 중앙값 채운 표
#    df_final  중복까지 지운 정제 완료 표        num_cols  숫자 열 이름
#    corr      숫자 열끼리 상관 표               top       판정과 상관 절댓값 큰 순
#    far       sensor_09 IQR 바깥인가 (참/거짓)
#    ai        AI4I 표 800행 8열                nc        AI4I 숫자 열 (UID 뺀 것)
#    ai_corr   고장여부와 상관 절댓값 큰 순       far_t     토크 IQR 바깥인가 (참/거짓)


# =====================================================================
# 실습 1 — 불러오고 첫 점검 5가지
# =====================================================================
# [문제] 어떤 데이터든 첫 5분은 같습니다 — 크기 · 자료형 · 결측 · 이상치 · 중복.
#        이상치는 실습 4 에서 따로 봅니다. 여기선 나머지 넷을 셉니다.
#     ① 공정 파일을 df 로 읽어 shape 를 찍고, 앞 3줄을 찍으세요
#     ② info() 로 자료형을 보고, 판정 값마다 몇 줄인지 딕셔너리로 찍으세요
#     ③ 표 전체의 결측 칸 수와 중복 행 수를 정수로 찍으세요
#
# [예상 결과]
#   ① shape (302, 22)
#   ② info 맨 아래 dtypes: float64(20), int64(1), str(1)  ← str 하나가 측정시각
#      판정 {-1: 282, 1: 20}
#   ③ 결측 746칸 / 중복 2행
#
#  ── 힌트는 3단입니다. 막힐 때 한 단씩만 열어 보세요 ────────────────
#   [1단 · 방향만]
#     ① CSV 를 표로 읽는 Pandas 함수. 한글 파일이라 인코딩을 적습니다
#     ② info 는 스스로 찍는 메서드입니다. 값 세기는 "값마다 몇 개" 메서드
#     ③ 결측인가를 묻고 두 번 더하면 표 전체 합이 됩니다
#   [2단 · 쓸 이름]
#     ① pd.read_csv(PROC, encoding="utf-8-sig") · df.shape · df.head(3)
#     ② df.info() · df["판정"].value_counts().to_dict()
#     ③ df.isna().sum().sum() · df.duplicated().sum()
#   [3단 · 거의 정답]
#     ② df.info() 는 print 로 감싸지 않습니다. 감싸면 끝에 None 이 하나 더 찍혀요
#     ③ int(df.isna().sum().sum()) 처럼 int 로 감싸면 숫자만 깔끔하게 나옵니다
#  ─────────────────────────────────────────────────────────────────
#
# [결과 해석] 302줄 중 불량은 20줄뿐입니다. ★불균형 데이터예요.
#   불량 그룹 평균은 20개로 낸 숫자라 우연에 크게 흔들립니다. 실습 5 에서 기억해 두세요.
#   결측 746칸 — 302 x 22 = 6644칸 중 11% 쯤이 비어 있습니다. 청소가 필요한 표예요.
#   중복 2행은 측정시각까지 같은 줄입니다. 같은 제품이 두 번 적혔을 가능성이 큽니다.

print("=" * 60)
print("[실습 1] 불러오고 첫 점검 5가지")

# TODO ① df 로 읽고 shape 와 앞 3줄을 찍으세요
df = pd.read_csv(PROC, encoding="utf-8-sig")
print("shape:", df.shape)
print(df.head(3))

# TODO ② 자료형과 판정 값마다 줄 수를 찍으세요
df.info()
print("판정 개수:", df["판정"].value_counts().to_dict())

# TODO ③ 결측 칸 수와 중복 행 수를 찍으세요
print(
    "결측:",
    int(df.isna().sum().sum()),
    "칸 / 중복:",
    int(df.duplicated().sum()),
    "행",
)


# =====================================================================
# 실습 2 — 요약 통계로 결측 진단
# =====================================================================
# [문제] describe 의 count 가 전체 줄 수(302)보다 작으면 그 열에 빈 칸이 있다는 뜻입니다.
#     ① describe 의 count 줄만 꺼내 찍고, count 가 302 보다 작은 열이 몇 개인지 찍으세요
#     ② 열별 결측 비율(%, 첫째 자리)을 ratio 로 두고, 높은 순 5개를 찍으세요
#     ③ 30% 를 넘는 열 이름을 drop_cols 로 두고 찍으세요
#
# [예상 결과]
#   ① count 가장 작은 열 sensor_12 180 / sensor_06 · sensor_18 182 ...
#      count 가 302 보다 작은 열 16개
#   ② sensor_12 40.4 · sensor_06 39.7 · sensor_18 39.7 · sensor_11 25.5 · sensor_05 25.2
#   ③ ['sensor_06', 'sensor_12', 'sensor_18']
#
#  ── 힌트는 3단입니다 ──────────────────────────────────────────────
#   [1단 · 방향만]
#     ① describe 결과도 표입니다. 줄 이름으로 한 줄을 꺼냅니다
#     ② 결측 개수 ÷ 전체 줄 수 x 100
#     ③ ratio 에서 30 보다 큰 것만 골라 그 이름(index)을 리스트로
#   [2단 · 쓸 이름]
#     ① cnt = df.describe().loc["count"] · (cnt < len(df)).sum()
#     ② ratio = (df.isna().sum() / len(df) * 100).round(1) · ratio.sort_values(ascending=False).head()
#     ③ drop_cols = ratio[ratio > 30].index.tolist()
#   [3단 · 거의 정답]
#     ① describe 는 숫자 열만 봅니다. 측정시각(글자)은 count 줄에 없어요
#     ③ .tolist() 를 빼면 Index([...]) 로 찍힙니다. 리스트로 바꿔 두면 읽기 쉽습니다
#  ─────────────────────────────────────────────────────────────────
#
# [결과 해석] 센서 20개 중 16개에 빈 칸이 있습니다. 빈 칸 없는 센서가 오히려 드물어요.
#   그런데 비율로 보면 갈립니다. 40% 가까이 빈 열 세 개, 그다음이 25% 대입니다.
#   ★ 개수보다 비율로 봐야 "지울까 채울까" 를 정할 수 있습니다(실습 3).
#   ★ 30% 는 법칙이 아니라 처음 배울 때 쓰는 기준점입니다. 이 표에선 40% 와 25% 사이가
#     벌어져 있어서 30% 가 깔끔하게 갈랐을 뿐이에요.

print("=" * 60)
print("[실습 2] 요약 통계로 결측 진단")

# TODO ① describe 의 count 줄과 302 보다 작은 열 수를 찍으세요
cnt = df.describe().loc["count"]
print(cnt)
print("count 가 302 보다 작은 열:", int((cnt < len(df)).sum()), "개")

# TODO ② 열별 결측 비율(ratio)을 만들고 높은 순 5개를 찍으세요
ratio = (df.isna().sum() / len(df) * 100).round(1)
print("결측 비율 높은 순:")
print(ratio.sort_values(ascending=False).head())

# TODO ③ 30% 초과 열(drop_cols)을 찍으세요
drop_cols = ratio[ratio > 30].index.tolist()
print("30% 초과:", drop_cols)


# =====================================================================
# 실습 3 — 결측 처리: 지우고 채우고 검증
# =====================================================================
# [문제] 많이 빈 열은 통째로 지우고, 일부만 빈 열은 중앙값으로 채웁니다.
#     ① drop_cols 를 지운 표를 df_clean 으로 두고, 열 수가 몇에서 몇으로 줄었는지 찍으세요
#     ② 채우기 ★전에 sensor_09 의 빈 칸 수 · 평균 · 중앙값(둘째 자리)을 찍으세요
#     ③ df_clean 의 빈 칸을 숫자 열 중앙값으로 채우고, 표 전체 남은 결측과
#        sensor_09 의 평균 · 중앙값을 다시 찍으세요
#
# [예상 결과]
#   ① 열 수 22 -> 19
#   ② 채우기 전 sensor_09 빈 칸 15개 / 평균 859.29 / 중앙값 859.61
#   ③ 남은 결측 0 / 채운 뒤 sensor_09 평균 859.3 / 중앙값 859.61
#
#  ── 힌트는 3단입니다 ──────────────────────────────────────────────
#   [1단 · 방향만]
#     ① 열 이름 목록을 주고 열을 지우는 메서드
#     ② 한 열을 꺼내 빈 칸 세기 · 평균 · 중앙값
#     ③ 빈 칸을 채우는 메서드에 "열마다 중앙값" 을 통째로 넘깁니다
#   [2단 · 쓸 이름]
#     ① df.drop(columns=drop_cols) · df.shape[1] · df_clean.shape[1]
#     ② df_clean["sensor_09"].isna().sum() · .mean() · .median()
#     ③ df_clean.fillna(df_clean.median(numeric_only=True)) · .isna().sum().sum()
#   [3단 · 거의 정답]
#     ③ numeric_only=True 를 빼면 측정시각(글자) 때문에 오류가 납니다
#        fillna 도 새 표를 돌려줍니다. df_clean = df_clean.fillna(...) 로 받아야 남아요
#  ─────────────────────────────────────────────────────────────────
#
# [결과 해석] ③을 보세요. 중앙값은 859.61 그대로, 평균만 859.29 → 859.30 으로 조금 움직였습니다.
#   중앙값으로 15칸을 채웠으니 가운데 값은 안 바뀌고, 평균만 가운데 쪽으로 살짝 끌려간 거예요.
#   ★ 채우기는 공짜가 아닙니다. 없던 값을 15개 만들어 넣었고, 그 값은 전부 똑같습니다.
#     그래서 보고서에는 "몇 열을 지우고 무엇으로 채웠는지" 를 꼭 적습니다(실습 8).
#   ★ 중앙값을 쓰는 이유 — 평균보다 이상치에 덜 흔들립니다. 이 표엔 이상치가 많습니다(실습 4).

print("=" * 60)
print("[실습 3] 결측 처리: 지우고 채우고 검증")

# TODO ① drop_cols 를 지워 df_clean 을 만들고 열 수 변화를 찍으세요
df_clean = df.drop(columns=drop_cols)
print("열 수:", df.shape[1], "->", df_clean.shape[1])

# TODO ② 채우기 전 sensor_09 의 빈 칸 수·평균·중앙값을 찍으세요
s9 = df_clean["sensor_09"]
print(
    "채우기 전 sensor_09 빈 칸:",
    int(s9.isna().sum()),
    "개 / 평균:",
    round(float(s9.mean()), 2),
    "/ 중앙값:",
    round(float(s9.median()), 2),
)

# TODO ③ 중앙값으로 채우고 남은 결측과 sensor_09 평균·중앙값을 찍으세요
df_clean = df_clean.fillna(df_clean.median(numeric_only=True))
print("남은 결측:", int(df_clean.isna().sum().sum()))
print(
    "채운 뒤 sensor_09 평균:",
    round(float(df_clean["sensor_09"].mean()), 2),
    "/ 중앙값:",
    round(float(df_clean["sensor_09"].median()), 2),
)


# =====================================================================
# 실습 4 — IQR 로 이상치 세기, 중복 지우고 저장
# =====================================================================
# [문제] 이상치는 ★세기만 하고 지우지 않습니다. 지우는 건 중복만입니다.
#     ① sensor_09 의 Q1 · Q3 · 정상 범위(Q1 - 1.5 x IQR ~ Q3 + 1.5 x IQR)를 찍고,
#        범위 바깥(far)이 몇 개인지, 그중 불량(판정 1)이 몇 개인지 찍으세요
#     ② 같은 방법을 sensor_03 과 sensor_01 에도 해서, 센서마다 바깥 수 · 그중 불량 수를 찍으세요
#        (반복문 하나로 돌리면 깔끔합니다)
#     ③ df_clean 에서 중복을 지워 df_final 로 두고 줄 수 변화를 찍으세요.
#        CLEAN 경로에 저장하고, ★다시 읽어서 shape 가 같은지 찍으세요
#
# [예상 결과]
#   ① Q1 858.47 / Q3 860.24 / 정상 범위 855.8 ~ 862.9 / 바깥 41개 · 그중 불량 20개 (전체 불량 20개)
#   ②   sensor_09  바깥 41개 · 불량 20개
#       sensor_03  바깥  0개 · 불량  0개
#       sensor_01  바깥 23개 · 불량  3개
#   ③ 302 -> 300 / 다시 읽은 shape (300, 19) · 저장한 df_final 과 같음 True
#
#  ── 힌트는 3단입니다 ──────────────────────────────────────────────
#   [1단 · 방향만]
#     ① 25% · 75% 지점의 값을 구하는 메서드. "아래로 넘거나 또는 위로 넘거나" 를 | 로 묶습니다
#     ② ①을 그대로 for 안에 넣고 열 이름만 바꿉니다
#     ③ 중복 지우기 메서드 하나, CSV 로 저장하는 메서드 하나
#   [2단 · 쓸 이름]
#     ① v.quantile(0.25) · v.quantile(0.75) · far = (v < low) | (v > high)
#        df_clean.loc[far, "판정"] == 1 을 .sum()
#     ② for col in ["sensor_09", "sensor_03", "sensor_01"]:
#     ③ df_clean.drop_duplicates() · df_final.to_csv(CLEAN, index=False, encoding="utf-8-sig")
#   [3단 · 거의 정답]
#     ① low, high = Q1 - 1.5 * IQR, Q3 + 1.5 * IQR · ★and/or 가 아니라 | 입니다
#     ② 반복문이 끝나면 far 에는 sensor_01 의 것이 남습니다. 실습 8 에선 sensor_09 의 far 가
#        필요하니, 반복문 안에서는 다른 이름(f)을 쓰세요
#     ③ index=False 를 빼면 다시 읽을 때 쓸데없는 열이 하나 생겨 shape 가 (300, 20) 이 됩니다
#  ─────────────────────────────────────────────────────────────────
#
# [결과 해석] ①이 이 단원에서 가장 중요한 숫자입니다. 불량 20개가 ★전부 sensor_09 의 IQR 바깥에 있어요.
#   이 41개를 "나쁜 값" 이라고 지웠다면 불량 신호를 통째로 버린 셈입니다.
#   ★비유★ 체온계가 39도를 찍었다고 "이상한 값" 이라며 지우면, 열이 나는 환자를 놓칩니다.
#     ★ 깨지는 지점 — 체온 39도는 무슨 뜻인지 우리가 압니다.
#       sensor_09 는 무엇을 재는 센서인지조차 파일에 없습니다. 그래서 더더욱 지우지 않고 셉니다.
#   ②를 보면 센서마다 다릅니다. sensor_03 은 바깥이 0개, sensor_01 은 23개 중 불량이 3개뿐이에요.
#   ★ 하나만 보고 "이상치 = 불량" 이라고 결론 내지 않습니다.

print("=" * 60)
print("[실습 4] IQR 로 이상치 세기, 중복 지우고 저장")

# TODO ① sensor_09 의 Q1·Q3·정상 범위, 바깥 수와 그중 불량 수를 찍으세요
v = df_clean["sensor_09"]
Q1, Q3 = v.quantile(0.25), v.quantile(0.75)
IQR = Q3 - Q1
low, high = Q1 - 1.5 * IQR, Q3 + 1.5 * IQR
far = (v < low) | (v > high)
print("Q1:", round(float(Q1), 2), "/ Q3:", round(float(Q3), 2))
print("정상 범위:", round(float(low), 1), "~", round(float(high), 1))
print(
    "바깥:",
    int(far.sum()),
    "개 / 그중 불량:",
    int((df_clean.loc[far, "판정"] == 1).sum()),
    "개 / 전체 불량:",
    int((df_clean["판정"] == 1).sum()),
    "개",
)

# TODO ② 센서 세 개의 바깥 수와 그중 불량 수를 한 줄씩 찍으세요
for col in ["sensor_09", "sensor_03", "sensor_01"]:
    c = df_clean[col]
    q1, q3 = c.quantile(0.25), c.quantile(0.75)
    lo, hi = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
    f = (c < lo) | (c > hi)
    n_bad = int((df_clean.loc[f, "판정"] == 1).sum())
    print(f"{col}  바깥 {int(f.sum()):>2}개 · 불량 {n_bad:>2}개")

# TODO ③ 중복을 지워 df_final 을 만들고 저장한 뒤 다시 읽어 확인하세요
df_final = df_clean.drop_duplicates()
print("중복 제거:", len(df_clean), "->", len(df_final))
df_final.to_csv(CLEAN, index=False, encoding="utf-8-sig")
chk = pd.read_csv(CLEAN, encoding="utf-8-sig")
print("다시 읽은 shape:", chk.shape, "/ 같은가:", chk.shape == df_final.shape)


# =====================================================================
# 실습 5 — 기초 통계와 판정별 그룹 통계
# =====================================================================
# [문제] 평균과 중앙값을 나란히 보고, 판정별로 나눠 어디서 다른지 봅니다. (여기부터 df_final)
#     ① sensor_01 의 평균 · 중앙값 · 표준편차(둘째 자리)를 찍으세요
#     ② 판정별 sensor_01 의 평균 · 표준편차 · 개수를 표로 찍으세요 (둘째 자리)
#     ③ 같은 표를 sensor_09 로도 찍으세요
#
# [예상 결과]
#   ① 평균 75.54 / 중앙값 79.15 / 표준편차 22.4
#   ②        mean    std  count
#      -1   75.00  21.14    280
#       1   83.11  35.65     20
#   ③ -1   859.51   1.84    280
#       1   856.24   6.03     20
#
#  ── 힌트는 3단입니다 ──────────────────────────────────────────────
#   [1단 · 방향만]
#     ① 한 열을 꺼내 세 가지를 잽니다
#     ② 판정으로 묶고, 그 열에 여러 통계를 한 번에 붙이는 메서드
#     ③ ②에서 열 이름만 바꿉니다
#   [2단 · 쓸 이름]
#     ① s = df_final["sensor_01"] · s.mean() · s.median() · s.std()
#     ② df_final.groupby("판정")["sensor_01"].agg(["mean", "std", "count"]).round(2)
#   [3단 · 거의 정답]
#     ② "count" 를 꼭 같이 넣으세요. 평균만 보면 20개짜리 평균이라는 걸 잊습니다
#  ─────────────────────────────────────────────────────────────────
#
# [결과 해석] ① 평균 75.54 가 중앙값 79.15 보다 작습니다. ★낮은 쪽 꼬리가 긴 분포예요.
#   몇몇 낮은 값이 평균을 아래로 끌어내렸습니다.
#   ② 불량 평균 83.11 이 통과 75.00 보다 높지만, 불량 표준편차가 35.65 로 큽니다. 개수는 20 이에요.
#   ★ 20개로 낸 평균이 이만큼 흩어져 있으면 "불량은 sensor_01 이 높다" 고 말하기 어렵습니다.
#   ③ sensor_09 는 다릅니다. 불량 평균이 ★더 낮고(856.24 대 859.51),
#     통과 쪽 표준편차가 1.84 로 아주 좁습니다. 3 넘게 차이 나면 통과 범위에서 한참 벗어난 거예요.
#     실습 4 에서 불량 20개가 전부 IQR 바깥이었던 이유가 이겁니다.

print("=" * 60)
print("[실습 5] 기초 통계와 판정별 그룹 통계")

# TODO ① sensor_01 의 평균·중앙값·표준편차를 찍으세요
s = df_final["sensor_01"]
print(
    "sensor_01 평균:",
    round(float(s.mean()), 2),
    "/ 중앙값:",
    round(float(s.median()), 2),
    "/ 표준편차:",
    round(float(s.std()), 2),
)

# TODO ② 판정별 sensor_01 의 평균·표준편차·개수를 찍으세요
print(df_final.groupby("판정")["sensor_01"].agg(["mean", "std", "count"]).round(2))

# TODO ③ 판정별 sensor_09 의 평균·표준편차·개수를 찍으세요
print(df_final.groupby("판정")["sensor_09"].agg(["mean", "std", "count"]).round(2))


# =====================================================================
# 실습 6 — 상관 분석과 그래프
# =====================================================================
# [문제] 판정과 함께 움직이는 센서를 찾고, 목적에 맞는 그래프로 봅니다.
#     ① 숫자 열(num_cols)로 상관 표(corr)를 만들고, 판정과의 상관 ★절댓값 큰 순 6개(top)를
#        셋째 자리로 찍으세요
#     ② top 의 2 ~ 4위 센서에 대해 ★부호를 살린 상관을 찍으세요
#     ③ sensor_09 분포를 판정별 색으로 histplot 그리고 OUT 에 저장하세요
#     ④ 상관 heatmap 을 그리고 OUT 에 저장하세요. 저장됐는지 찍으세요
#
# [예상 결과]
#   ① 판정 1.0 / sensor_09 0.33 / sensor_10 0.133 / sensor_03 0.118 / sensor_13 0.111 / sensor_05 0.103
#   ② sensor_09 -0.33 · sensor_10 0.133 · sensor_03 -0.118
#   ③ ④ 그림 두 장, 저장됨 True
#
#  ── 힌트는 3단입니다 ──────────────────────────────────────────────
#   [1단 · 방향만]
#     ① 숫자 열만 고르는 메서드 → 상관 표 → 판정 열 → 절댓값 → 큰 순
#     ② 부호 있는 corr["판정"] 에서 top 의 이름 1 ~ 3번을 골라 꺼냅니다
#     ③ 값의 분포는 histplot, hue 로 판정을 나눕니다
#     ④ 여러 상관을 한 장에 보는 건 heatmap. 0 을 가운데 색으로
#   [2단 · 쓸 이름]
#     ① df_final.select_dtypes(include=np.number).columns · df_final[num_cols].corr()
#        corr["판정"].abs().sort_values(ascending=False)
#     ② corr["판정"].loc[top.index[1:4]]
#     ③ sns.histplot(data=df_final, x="sensor_09", hue="판정")
#     ④ sns.heatmap(corr, cmap="coolwarm", center=0) · plt.savefig(경로, dpi=150, bbox_inches="tight")
#   [3단 · 거의 정답]
#     ② top.index[0] 은 판정 자기 자신(1.0)입니다. 그래서 1 부터 자릅니다
#     ④ plt.figure(figsize=(10, 8)) 를 먼저 — 열이 20개 가까이라 기본 크기면 글자가 겹칩니다
#        savefig 는 ★show 보다 먼저. show 뒤에 저장하면 빈 그림이 저장됩니다
#  ─────────────────────────────────────────────────────────────────
#
# [결과 해석] 판정과 가장 크게 움직이는 센서는 sensor_09 (0.33) 이고, 2위와 차이가 큽니다.
#   ②의 부호를 보세요. sensor_09 는 ★음수 — sensor_09 가 낮을수록 판정이 1(불량) 쪽이라는 뜻이고,
#   실습 5 ③에서 불량 평균이 더 낮았던 것과 맞습니다. ①처럼 절댓값만 보면 이 방향이 사라져요.
#   ★ 상관은 인과가 아닙니다. sensor_09 가 불량의 ★원인인지는 이 표로 알 수 없습니다.
#     둘 다 다른 무언가 때문에 같이 움직였을 수도 있어요. 강한 상관은 "여기부터 보자" 는 단서입니다.
#   ★ 0.33 은 강하다고 하기엔 어중간한 숫자입니다. 불량이 20개뿐이라 상관도 그 20개에 크게 좌우됩니다.

print("=" * 60)
print("[실습 6] 상관 분석과 그래프")

# TODO ① num_cols, corr, top 을 만들고 상위 6개를 찍으세요
num_cols = df_final.select_dtypes(include=np.number).columns
corr = df_final[num_cols].corr()
top = corr["판정"].abs().sort_values(ascending=False)
print(top.head(6).round(3))

# TODO ② 2~4위 센서의 부호 있는 상관을 찍으세요
print(corr["판정"].loc[top.index[1:4]].round(3))

# TODO ③ sensor_09 분포를 판정별로 그리고 저장하세요
sns.histplot(data=df_final, x="sensor_09", hue="판정")
plt.title("sensor_09 분포 (판정별)")
plt.savefig(os.path.join(OUT, "sensor_09_분포.png"), dpi=150, bbox_inches="tight")
plt.show()

# TODO ④ 상관 heatmap 을 그리고 저장한 뒤 저장됐는지 찍으세요
plt.figure(figsize=(10, 8))
sns.heatmap(corr, cmap="coolwarm", center=0)
plt.title("센서 상관 heatmap")
save = os.path.join(OUT, "공정_상관_heatmap.png")
plt.savefig(save, dpi=150, bbox_inches="tight")
plt.show()
print("저장됨:", os.path.exists(save))


# =====================================================================
# 실습 7 — AI4I 에 같은 흐름 반복
# =====================================================================
# [문제] 뼈대(7단계)는 같고 데이터만 바뀝니다. 결측이 없으니 그룹 비교와 이상치에 힘을 줍니다.
#     ① AI4I 를 ai 로 읽어 shape · 결측 칸 수 · 중복 행 수, 제품타입별 줄 수를 찍으세요
#     ② 제품타입별 고장 건수와 고장 비율(셋째 자리)을 찍으세요
#     ③ UID 를 뺀 숫자 열(nc)로 고장여부와의 상관 절댓값 큰 순(ai_corr) 4개를 찍고,
#        고장여부별 공구마모_min 의 평균 · 개수를 찍으세요
#     ④ 토크_Nm 의 IQR 바깥(far_t)이 몇 개인지, 그중 고장이 몇 개인지 찍으세요
#     ⑤ nc 의 상관 heatmap 을 숫자까지 넣어 그리고 저장하세요
#
# [예상 결과]
#   ① (800, 8) / 결측 0 / 중복 0 / {'L': 410, 'M': 229, 'H': 161}
#   ② 고장 건수 H 12 · L 22 · M 14 / 고장 비율 H 0.075 · L 0.054 · M 0.061
#   ③ 고장여부 1.0 / 공구마모_min 0.22 / 토크_Nm 0.093 / 공정온도_K 0.025
#      공구마모 평균 — 정상(0) 125.2 · 752줄 / 고장(1) 191.2 · 48줄
#   ④ 토크 정상 범위 14.91 ~ 66.61 / 바깥 6개 · 그중 고장 0개
#   ⑤ 그림 한 장, 저장됨 True
#
#  ── 힌트는 3단입니다 ──────────────────────────────────────────────
#   [1단 · 방향만]
#     ① 실습 1 과 같은 세 줄 + 값 세기
#     ② 고장여부는 0/1 이라 ★합이 곧 건수, 평균이 곧 비율입니다
#     ③ 숫자 열에서 UID 만 빼는 메서드가 있습니다. 그다음은 실습 6 ①과 같습니다
#     ④ 실습 4 ①과 같은 계산, 열만 토크_Nm
#     ⑤ 열이 적으니 칸 안에 숫자를 적는 손잡이를 켭니다
#   [2단 · 쓸 이름]
#     ① ai["제품타입"].value_counts().to_dict()
#     ② ai.groupby("제품타입")["고장여부"].sum() · .mean().round(3)
#     ③ ai.select_dtypes(include=np.number).columns.drop("UID")
#        ai.groupby("고장여부")["공구마모_min"].agg(["mean", "count"])
#     ④ far_t = (t < lo) | (t > hi) · ai.loc[far_t, "고장여부"].sum()
#     ⑤ sns.heatmap(ai[nc].corr(), annot=True, fmt=".2f", cmap="coolwarm", center=0)
#   [3단 · 거의 정답]
#     ② 딕셔너리로 찍으면 한 줄에 나옵니다 — .to_dict()
#     ③ UID 는 1, 2, 3 ... 번호일 뿐입니다. 넣으면 "번호가 클수록 고장" 같은 헛소리가 나올 수 있어요
#  ─────────────────────────────────────────────────────────────────
#
# [결과 해석] ② 고장 비율은 H 가 가장 높지만 H 는 161줄, 고장 12건입니다.
#   7.5% 와 5.4% 의 차이는 고장 몇 건만 달라져도 뒤집힐 수 있는 크기예요. ★건수를 같이 봅니다.
#   ③ 고장과 가장 함께 움직이는 건 공구마모_min (0.22). 고장 줄의 공구마모 평균이 191.2 로
#     정상 125.2 보다 한참 큽니다. 열 이름이 뜻을 말해 주니 공정 데이터보다 해석이 쉽습니다.
#   ④ ★토크 이상치 6개 중 고장은 0개입니다. 실습 4 의 sensor_09 와 정반대예요.
#     같은 IQR 을 썼는데 한쪽은 불량 20개를 전부 품었고, 한쪽은 고장을 하나도 안 품었습니다.
#   ★ 그러니 "토크 이상치가 고장과 관련 있다" 고 말하면 안 됩니다. 이 표에선 오히려 관련이 없었어요.
#     이상치는 지우지도, 믿지도 말고 — ★세어서 확인합니다.

print("=" * 60)
print("[실습 7] AI4I 에 같은 흐름 반복")

# TODO ① ai 를 읽고 shape·결측·중복·제품타입별 줄 수를 찍으세요
ai = pd.read_csv(AI4I, encoding="utf-8-sig")
print(
    "shape:",
    ai.shape,
    "/ 결측:",
    int(ai.isna().sum().sum()),
    "/ 중복:",
    int(ai.duplicated().sum()),
)
print("제품타입:", ai["제품타입"].value_counts().to_dict())

# TODO ② 제품타입별 고장 건수와 고장 비율을 찍으세요
print("고장 건수:", ai.groupby("제품타입")["고장여부"].sum().to_dict())
print("고장 비율:", ai.groupby("제품타입")["고장여부"].mean().round(3).to_dict())

# TODO ③ nc 와 ai_corr 을 만들어 상위 4개를 찍고, 고장여부별 공구마모 평균·개수를 찍으세요
nc = ai.select_dtypes(include=np.number).columns.drop("UID")
ai_corr = ai[nc].corr()["고장여부"].abs().sort_values(ascending=False)
print(ai_corr.head(4).round(3))
print(ai.groupby("고장여부")["공구마모_min"].agg(["mean", "count"]).round(1))

# TODO ④ 토크 IQR 바깥 수와 그중 고장 수를 찍으세요
t = ai["토크_Nm"]
q1, q3 = t.quantile(0.25), t.quantile(0.75)
lo, hi = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
far_t = (t < lo) | (t > hi)
print("토크 정상 범위:", round(float(lo), 2), "~", round(float(hi), 2))
print(
    "바깥:",
    int(far_t.sum()),
    "개 / 그중 고장:",
    int(ai.loc[far_t, "고장여부"].sum()),
    "개",
)

# TODO ⑤ nc 의 상관 heatmap 을 숫자까지 넣어 그리고 저장하세요
plt.figure(figsize=(7, 5))
sns.heatmap(ai[nc].corr(), annot=True, fmt=".2f", cmap="coolwarm", center=0)
plt.title("AI4I 측정값 상관")
save_ai = os.path.join(OUT, "AI4I_상관_heatmap.png")
plt.savefig(save_ai, dpi=150, bbox_inches="tight")
plt.show()
print("저장됨:", os.path.exists(save_ai))


# =====================================================================
# 실습 8 — 다섯 줄 보고서
# =====================================================================
# [문제] 오늘 낸 숫자로 보고서를 씁니다. print 다섯 줄이면 됩니다.
#        규칙은 01단원과 같습니다 — ★숫자를 적고 · 분모를 적고 · 한계를 적는다.
#     ① 공정 데이터 개요 — ★전체 줄 수와 불량 건수 · 비율을 한 줄로
#     ② 전처리 — 지운 열 수와 이름, 채운 방법, 지운 중복 줄 수를 한 줄로
#     ③ 발견 — 판정과 상관 1위 센서와 그 상관(부호 포함), IQR 바깥에 든 불량이
#        ★전체 불량 몇 개 중 몇 개인지 한 줄로
#     ④ AI4I — 고장과 상관 1위 열, 그리고 토크 이상치 중 고장 수를 ★이상치 수와 함께 한 줄로
#     ⑤ ★모르는 것을 한 줄로
#
# [예상 결과] 이런 다섯 줄이 나오면 됩니다
#   1) 공정 데이터 302줄 중 판정 1(불량)은 20건(6.6%)입니다.
#   2) 결측 30% 초과 3열(sensor_06, sensor_12, sensor_18)을 지우고 나머지는 중앙값으로 채웠으며, 중복 2줄을 지웠습니다.
#   3) 판정과 상관 1위는 sensor_09(-0.330)이고, 불량 20건 중 20건이 sensor_09 IQR 바깥에 있습니다.
#   4) AI4I 800줄에서 고장과 상관 1위는 공구마모_min(0.220)이고, 토크 이상치 6개 중 고장은 0건입니다.
#   5) 센서가 무엇을 재는지, 단위, sensor_09 가 불량의 원인인지는 확인하지 못했습니다.
#
#  ── 힌트 ──────────────────────────────────────────────────────────
#   앞 실습에서 만든 변수(df · drop_cols · df_clean · df_final · corr · top · far · ai · ai_corr · far_t)를
#   그대로 f-string 에 넣으세요. 판정 1 이 몇 %인지는 (df["판정"] == 1).mean() * 100 입니다.
#   리스트를 "a, b, c" 로 붙이는 건 ", ".join(drop_cols) 입니다.
#   숫자를 ★손으로 베껴 적지 마세요. 데이터가 바뀌면 보고서가 거짓말이 됩니다.
#  ─────────────────────────────────────────────────────────────────
#
# [결과 해석] 3번 줄과 5번 줄이 짝입니다. "sensor_09 를 우선 점검하자" 는 ★다음 행동은 정당하지만,
#   "sensor_09 때문에 불량이 난다" 는 이 표로 쓸 수 없는 문장입니다. 상관은 인과가 아니니까요.
#   4번 줄을 "토크 이상치가 고장 신호" 로 바꿔 쓰면 ★틀린 보고서가 됩니다. 0건이었습니다.
#   ★ 오늘 여러 번 본 장면 — 같은 도구(IQR · 상관)가 데이터마다 다른 답을 냅니다.
#     그래서 결론은 도구가 아니라 ★숫자를 보고 씁니다. 그리고 그 숫자의 분모(20건, 800줄)를 같이 적어요.

print("=" * 60)
print("[실습 8] 다섯 줄 보고서")

# TODO ①~⑤ 다섯 줄을 f-string 으로 찍으세요
n_total = len(df)
n_bad = int((df["판정"] == 1).sum())
bad_pct = (df["판정"] == 1).mean() * 100
best = top.index[1]
best_r = corr.loc[best, "판정"]
far_bad = int((df_clean.loc[far, "판정"] == 1).sum())
ai_best = ai_corr.index[1]

print(f"1) 공정 데이터 {n_total}줄 중 판정 1(불량)은 {n_bad}건({bad_pct:.1f}%)입니다.")
print(
    f"2) 결측 30% 초과 {len(drop_cols)}열({', '.join(drop_cols)})을 지우고 나머지는 중앙값으로 채웠으며, "
    f"중복 {len(df_clean) - len(df_final)}줄을 지웠습니다."
)
print(
    f"3) 판정과 상관 1위는 {best}({best_r:.3f})이고, "
    f"불량 {n_bad}건 중 {far_bad}건이 sensor_09 IQR 바깥에 있습니다."
)
print(
    f"4) AI4I {len(ai)}줄에서 고장과 상관 1위는 {ai_best}({ai_corr.iloc[1]:.3f})이고, "
    f"토크 이상치 {int(far_t.sum())}개 중 고장은 {int(ai.loc[far_t, '고장여부'].sum())}건입니다."
)
print("5) 센서가 무엇을 재는지, 단위, sensor_09 가 불량의 원인인지는 확인하지 못했습니다.")

print("=" * 60)
print("실습 8개 끝. 수고하셨습니다.")
