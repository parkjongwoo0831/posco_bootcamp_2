# ==================================
# 04 단원. Matplotlib 기초 - 선 그래프와 그래프 완성
# ==================================
# 교재: 17_01_선_그래프와_그래프_완성
# 목표: 선 그래프 그리기 -> 제목·축·범례 붙이기 -> 파일로 저장까지 한 흐름
#
# ★ 교재 예제는 '설비센서_샘플.csv'(설비명·일자·온도)를 씁니다.
#   레포에는 같은 역할의 17_열처리.csv 가 있어서 아래처럼 바꿔 읽습니다.
#     교재 설비명(A호기·B호기·C호기) -> 배치(로트A·로트B·로트C)
#     교재 일자                       -> 측정시각 (09:00 ~ 11:20, 10분 간격)
#     교재 온도 / 진동 / 소음          -> 온도 / OP값 / CP값

import os

import matplotlib.pyplot as plt  # matplotlib 안의 pyplot 을 plt 로 부름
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
OUT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "outputs", "04_Matplotlib_선그래프"
)
os.makedirs(OUT, exist_ok=True)


# ==================================
# 0. 왜 그래프로 보는가
# ==================================
# 사람 눈은 숫자 비교에 약하고 모양 알아보기에 강합니다.
# 같은 7일치 온도도
#   숫자표   62 · 63 · 64 · 66 · 69 · 73 · 78   -> 값 하나하나만 보임
#   선 그래프 오른쪽 위로 올라가는 선            -> "계속 오르네?" 가 바로 보임
# 그래서 시각화는 혼자 분석할 때도, 정비 담당자와 공유할 때도 쓰는 도구입니다.
#
# ★ matplotlib = 그래프 도구 전체(큰 공구 창고)
#   pyplot     = 그 안에 자주 쓰는 공구함. 별명은 plt (np, pd 처럼 모두가 쓰는 약속)
#   import 할 때 흔한 실수: 가운데 점 빠뜨리기 · 철자 틀리기 · as 빠뜨리기


# ==================================
# 1. 한글 폰트 설정 - 모든 그래프 파일 맨 위 준비물
# ==================================
# 한글이 네모(□)로 깨지는 건 코드 오류가 아니라 글꼴 문제입니다.
# matplotlib 기본 글꼴에는 한글 모양이 없어서 그렇습니다.
#   윈도우·코랩: 'Malgun Gothic'   맥: 'AppleGothic'
plt.rcParams["font.family"] = "Malgun Gothic"
# 한글 글꼴을 쓰면 마이너스(-) 기호가 깨집니다. "어제보다 -3도" 같은 값에 필수
plt.rcParams["axes.unicode_minus"] = False
# ★ 외우지 말고 이 두 줄을 복사해서 붙여 쓰는 습관


# ==================================
# 2. 그래프 그리는 기본 4단계
# ==================================
# STEP 1 준비    import · 데이터를 변수에 담기
# STEP 2 그리기  plot 같은 명령 (화면엔 아직 안 나옴)
# STEP 3 꾸미기  title · xlabel · legend
# STEP 4 보여주기 show  <- 이 줄을 만나야 그제서야 화면에 나타남
#
# ★ show 는 마침표. 맨 마지막에 한 번만.
#   중간에 쓰면 그 뒤에 꾸민 내용은 반영이 안 되고, 그래프가 여러 장으로 쪼개짐

print("=" * 60)
print("[2] 실습 1 - 환경 준비와 첫 그래프")
요일 = [1, 2, 3, 4, 5]
온도 = [58, 60, 63, 61, 66]
plt.plot(요일, 온도)
plt.show()
# 예상 결과: 오른쪽 위로 올라가는 선 그래프 한 장


# ==================================
# 3. plt.plot() - 점을 선으로 잇기
# ==================================
# plt.plot(x, y) 는 x와 y를 같은 순서끼리 짝지어 점을 만들고 순서대로 잇습니다.
#   x = [1,2,3], y = [10,20,15] -> (1,10) (2,20) (3,15) 세 점을 이음
# ★ x와 y 개수는 반드시 같아야 함. 다르면 짝이 안 맞아 오류
# ★ 선 그래프는 시간처럼 "이어지는" 변화에 어울림
#   A호기·B호기처럼 순서가 없는 항목 비교는 막대 그래프 (05단원)

print("=" * 60)
print("[3] x 를 생략하면 x 는 0부터 자동 번호")
plt.plot([62, 63, 65, 68, 72])  # x축은 0,1,2,3,4 자동
plt.show()
# 파이썬은 순서를 0부터 세기 때문. 측정 순서만 보면 될 때 빠른 확인용


# ==================================
# 4. 선 꾸미기 - color · linestyle · marker
# ==================================
# 옵션은 데이터 뒤에 쉼표로 계속 이어 붙입니다.
#   color      'red' 'blue' 'green' 'orange' 'black' 'gray'  (따옴표 필수)
#              빨강 = 위험, 파랑 = 안정처럼 의미를 담아 쓰기
#   linestyle  '-' 실선(기본) / '--' 점선  -> 흑백 인쇄에서도 구분됨
#   marker     'o' 동그라미 / 's' 네모     -> 실제 측정값이 어디 찍혔는지 보여 줌
#
# ★ 그래프 준비가 절반 - 그릴 데이터 점검 세 가지
#   ① 숫자인지 (문자열이면 안 됨)  ② 결측치는 isna · dropna 로 미리 처리
#   ③ 날짜·시각은 sort_values 로 정렬해야 선이 제대로 그려짐

df = pd.read_csv(LOT, encoding="utf-8-sig")
print("=" * 60)
print("[4] 실습 2 - 선 그래프 직접 그리기")
print("    shape:", df.shape, "/ 배치 종류:", df["배치"].unique().tolist())
# 예상: (44, 6) / ['로트A', '로트B', '로트C']  (로트C 는 14줄 - 09:00 이 비어 있음)

a = df[df["배치"] == "로트A"]
plt.plot(a["측정시각"], a["온도"])  # 기본
plt.plot(a["측정시각"], a["온도"], color="green")  # 색
plt.plot(a["측정시각"], a["온도"], color="red", linestyle="--", marker="o")
plt.show()
# ★ show 전까지 그린 선은 한 그래프에 겹칩니다. 세 줄을 따로 보려면
#   줄마다 plt.show() 를 넣어 보세요.


# ==================================
# 5. 여러 선 겹쳐 그리기 + 범례
# ==================================
# plot 을 여러 번 쓰면 show 전까지 모든 선이 한 그래프에 겹칩니다.
# 색을 안 정하면 알아서 다르게 골라 줍니다.
# label = 각 선의 이름 적어 두기 / legend = 그 이름을 범례로 보여 주기
# ★ legend 줄을 빠뜨리면 label 을 붙여도 범례가 안 나옴 - 가장 흔한 실수
# ★ 단위가 비슷한 것끼리만 겹치기.
#   온도(850대)와 CP값(0.45)을 같이 그리면 CP값 선이 바닥에 깔려 안 보임

print("=" * 60)
print("[5] 실습 3 - 센서값 추세 선 그래프")
c = df[df["배치"] == "로트C"]
plt.plot(c["측정시각"], c["온도"], marker="o")  # 로트C 추세
plt.show()

plt.plot(a["측정시각"], a["온도"], label="로트A")
plt.plot(c["측정시각"], c["온도"], label="로트C")  # 겹쳐 비교
plt.legend()
plt.show()


# ==================================
# 6. 그래프 완성 - 제목 · 축 이름 · 눈금 · 범례 위치
# ==================================
# 제목·축·범례가 없는 그래프는 미완성
#   제목 없음  -> 며칠 뒤엔 그린 사람도 무슨 그래프인지 모름
#   축 이름 없음 -> 가로축 숫자가 날짜인지 순서인지 모름
#   범례 없음  -> 선이 여럿이면 어느 게 어떤 설비인지 모름
#
#   plt.title('제목')      위쪽 가운데. 좋은 제목 = 설비명 + 값 + 기준
#                         나쁜 예 '온도' / 좋은 예 '로트C 시각별 온도 변화'
#   plt.xlabel / ylabel   축 이름에는 단위까지  온도(℃) · 진동(mm/s)
#   plt.xticks(위치, 글자) 데이터는 그대로 두고 눈금 글자만 교체. 두 목록 길이 같게
#                         긴 글자는 rotation=45 로 기울이기
#   plt.legend(loc=...)   'upper left' 'upper right' 'lower left' 'lower right'
#                         안 정하면 best - 덜 가리는 곳을 알아서 고름

print("=" * 60)
print("[6] 제목 + 두 축 이름 + 눈금 글자 바꾸기")
plt.plot([1, 2, 3, 4, 5], [62, 63, 65, 68, 72])
plt.title("시험 설비 요일별 온도 변화")
plt.xlabel("요일")
plt.ylabel("온도(℃)")
plt.xticks([1, 2, 3, 4, 5], ["월", "화", "수", "목", "금"])
plt.show()


# ==================================
# 7. 크기 · 격자 · 저장 · 색 코드
# ==================================
#   plt.figure(figsize=(가로, 세로))  도화지 크기(인치). ★ plot 보다 먼저
#                                    시간으로 길게 이어지면 (10, 4) 처럼 가로를 길게
#   plt.grid(True, alpha=0.3)        격자는 값 읽기를 돕는 보조선. 흐리게
#   plt.savefig('파일.png', dpi=150) ★ show 보다 먼저.
#                                    show 하면 그래프가 비워져서 뒤에 저장하면 빈 그림
#   색 코드 '#FF5733'                앞 두 자리 빨강·가운데 초록·뒤 파랑 세기
#                                    color picker 에서 골라 복사. 보고서 색 통일에 좋음
#
# ★ 코드 순서 - 펴고 -> 그리고 -> 달고 -> 찍고 -> 보여준다
#   figure -> plot -> title/xlabel/ylabel/legend -> savefig -> show
#   가운데 꾸미기 명령끼리는 순서를 바꿔도 결과가 같음

print("=" * 60)
print("[7] 실습 4 - 제목·축·범례 갖춘 완성형 그래프")
plt.figure(figsize=(10, 4))
plt.plot(a["측정시각"], a["온도"], label="로트A", color="blue", marker="o")
plt.plot(c["측정시각"], c["온도"], label="로트C", color="red", marker="s")
plt.title("로트A vs 로트C 온도 변화")
plt.xlabel("측정시각")
plt.ylabel("온도(℃)")
plt.xticks(rotation=45)
plt.grid(True, alpha=0.3)
plt.legend(loc="upper left")
plt.show()


print("=" * 60)
print("[7-1] 실습 5 - 반복문으로 세 배치 비교하고 저장")
plt.figure(figsize=(10, 4))
for name, color in [("로트A", "blue"), ("로트B", "green"), ("로트C", "red")]:
    sub = df[df["배치"] == name]
    plt.plot(sub["측정시각"], sub["온도"], label=name, color=color, marker="o")
plt.title("배치별 온도 비교")
plt.xlabel("측정시각")
plt.ylabel("온도(℃)")
plt.xticks(rotation=45)
plt.legend()
save = os.path.join(OUT, "배치별_온도.png")
plt.savefig(save, dpi=150, bbox_inches="tight")  # show 보다 먼저, tight = 축 이름 잘림 방지
plt.show()
print("    저장됨:", os.path.exists(save), "->", save)


print("=" * 60)
print("[7-2] 실습 6 - 한 배치의 여러 센서를 한 그래프에")
# 단위가 다르면 작은 값이 바닥에 깔립니다. 배수를 곱해 눈에 보이게 맞춥니다.
#   온도 850대 / OP값 0~100 / CP값 0.45 -> 온도에서 800을 빼고, CP값은 100배
# ★ 이건 모양(함께 움직이는지)을 보려는 보정. 실제 값을 읽을 땐 쓰면 안 됨
plt.figure(figsize=(10, 4))
plt.plot(c["측정시각"], c["온도"] - 800, label="온도-800", marker="o")
plt.plot(c["측정시각"], c["OP값"], label="OP값", marker="s")
plt.plot(c["측정시각"], c["CP값"] * 100, label="CP값(100배)", marker="^")
plt.title("로트C 센서 종합")
plt.xlabel("측정시각")
plt.ylabel("측정값")
plt.xticks(rotation=45)
plt.legend()
plt.show()


# ==================================
# 8. 정리 - 그래프가 안 보일 때 / 읽을 수 있는 그래프 점검표
# ==================================
#   증상       원인              점검
#   안 보임    show 누락          마지막 줄
#   길이 오류  x · y 개수 다름     len 비교
#   한글 깨짐  글꼴 설정 누락      파일 맨 위 rcParams
#   여러 장    show 를 중간에 여러 번
#
#   읽을 수 있는 그래프 = 제목 · 축 이름(단위) · 범례(선 여럿일 때) · 알맞은 크기
#   화려함보다 이 기본을 빠뜨리지 않는 게 신뢰를 만듦
