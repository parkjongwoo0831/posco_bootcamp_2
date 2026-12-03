# 문제 JSON 두 개를 template.html 에 넣어 index.html 을 만듭니다
# 사용법: python 퀴즈/build.py 문제1.json 문제2.json
import json
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
qs = []
for p in sys.argv[1:]:
    with open(p, encoding="utf-8") as f:
        qs += json.load(f)

qs.sort(key=lambda q: q["unit"])
assert len(qs) == 40, len(qs)
for q in qs:
    assert len(q["choices"]) == 4 and len(q["why"]) == 4 and q["answer"] in (0, 1, 2, 3), q["q"]
for u in range(1, 9):
    assert sum(q["unit"] == u for q in qs) == 5, u

with open(os.path.join(here, "template.html"), encoding="utf-8") as f:
    html = f.read()
data = json.dumps(qs, ensure_ascii=False).replace("</", "<\\/")
with open(os.path.join(here, "index.html"), "w", encoding="utf-8") as f:
    f.write(html.replace("/*QUESTIONS*/[]", data))
print("index.html 완성:", len(qs), "문제")
