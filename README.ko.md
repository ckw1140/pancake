# 수학 연구 노트

[English](README.md) · [검증 방법](#검증과-빌드) · [GitHub Actions](https://github.com/ckw1140/pancake/actions/workflows/check.yml)

팬케이크 정렬 문제를 연구하다 얻은 아이디어가 다른 문제로 어떻게 이어졌는지 기록합니다. 각 연구의 질문과 결과, 증명에 필요한 가정, 직접 재현할 수 있는 계산을 함께 정리합니다. 에르되시 811번의 무지개 순환 논문은 영문판과 한국어 원본을 함께 제공합니다.

## 주 연구 문제 · 덧셈표의 횡단선 수는 어떤 수로 나누어떨어질까?

행과 열에 같은 길이의 이진 벡터를 붙이고, 각 자리에서 두 비트를 더해 2로 나눈 나머지를 칸에 적습니다. 모든 행·열·기호를 정확히 한 번씩 쓰도록 칸을 고른 것이 **횡단선**입니다.

Davis, Jedwab, Wanless, Wiebe는 [논문 9절 질문 2](https://arxiv.org/pdf/2610.35611v2#page=17)에서 횡단선 수에 대해 이미 증명한 약수보다 더 큰 약수를 보장할 수 있는지 물었습니다. 이번 [독립 논문](transversal-divisibility/README.md)은 **8차 이상인 모든 초등 아벨 2군의 덧셈표**에서 더 큰 약수를 보장합니다. 원 논문의 분류에 따라 순환 유형별로 횡단선을 따로 세어도 각각의 개수가 이 약수로 나누어떨어집니다.

| 덧셈표 차수 | DJWW | [헥사곤 v1](https://hexagonmath.org/2612.10133v1) | 개정본 v2 |
| ---: | ---: | ---: | ---: |
| 32 | $2^{20}\cdot15$ | $2^{26}\cdot45$ | $2^{26}\cdot45$ |
| 64 | $2^{37}\cdot31$ | $2^{47}\cdot31$ | $2^{47}\cdot31$ |
| 128 | $2^{70}\cdot63$ | $2^{85}\cdot1323$ | $2^{85}\cdot1323$ |
| 256 | $2^{135}\cdot127$ | $2^{155}\cdot127$ | **$2^{156}\cdot127$** |
| 512 | $2^{264}\cdot255$ | $2^{290}\cdot34425$ | **$2^{292}\cdot34425$** |

[3쪽](transversal-divisibility/transversal-divisibility.pdf#page=3)에서 원 질문에 대한 짧은 증명을 읽을 수 있습니다. 개정본 [4–8쪽](transversal-divisibility/transversal-divisibility.pdf#page=4)에서는 닫힌 블록을 기준으로 2-플렉스를 분해해 각 영역을 독립적으로 채울 수 있음을 보입니다. 이로써 연결 성분이 몇 개든 $2^d+\binom{d+1}{2}$만큼의 2의 지수를 보장합니다. 256차부터 모든 차수에서 v1보다 강해집니다. 사람에 의한 검토는 아직 남아 있습니다.

32차에서는 보장하는 약수가 DJWW의 **192배**입니다. 실제 최대공약수 $2^{31}\cdot45$까지는 $2^5$가 더 남습니다. [11쪽](transversal-divisibility/transversal-divisibility.pdf#page=11)에서는 2의 지수가 정확히 31인 유일한 유형을 따로 셌습니다.

[12쪽 논문](transversal-divisibility/transversal-divisibility.pdf) · [TeX](transversal-divisibility/main.tex) · [선행 연구](transversal-divisibility/literature.md) · [검증 결과](transversal-divisibility/checked.txt)

## 주요 연구 성과 · 직사각 행렬의 퍼머넌트

**열을 하나 더 쓸 수 있으면 최댓값이 얼마나 커질까?** 모든 성분이 0 이상 1 이하이고 각 행의 합이 2일 때, 퍼머넌트의 최댓값은 $6\times 6$ 행렬에서 **8**, $6\times 7$ 행렬에서 **12**입니다. 두 행씩 두 쌍을 만들고 나머지 두 행이 여분의 열 하나를 공유하면 $2\times 2\times 3=12$를 얻습니다.

직사각 행렬의 퍼머넌트는 각 행에서 한 칸씩 고르되 같은 열을 두 번 쓰지 않는 모든 경우에 대해, 선택한 성분들의 곱을 더한 값입니다. [행을 쌍과 별 모양으로 묶는 정리](rectangular-permanents/README.md)는 행마다 합을 1 이상 2 이하로 미리 정하면, 그 조건을 만족하는 행렬 전체에서 퍼머넌트의 최댓값을 구해 줍니다.

- **여분의 열이 하나일 때** 행의 합을 정렬한 뒤 쌍의 개수를 바꿔 가며 비교하면 $O(n\log n)$번의 비교와 산술 연산으로 최댓값을 구할 수 있습니다.
- **텐서로 확장하면** 첫 번째 인덱스를 고정한 각 단면의 합만 지정할 때, 여분의 좌표를 여러 축에 어떻게 배분해도 총개수가 같으면 최댓값이 같습니다.
- **여분의 열 개수를 $t\ge 2$로 고정하면** 최댓값을 구하는 문제는 NP-난해합니다. 행의 합을 공통분모로 표현해 입력하면 의사다항 시간 알고리즘을 쓸 수 있습니다.
- **여분의 열 개수 $t$가 입력에 포함되면** 최댓값이 **2 이상**인지 판정하는 문제는 행의 수가 $n=3t$인 행렬로 제한해도 강한 NP-완전 문제입니다.

[여섯 쪽 원고](rectangular-permanents/rectangular-permanents.pdf)는 [가중 정확 덮개 원고 5–6절](cover-extrema/cover-extrema.pdf)을 확장한 연구입니다. [Hexagon 공개본 v1](https://hexagonmath.org/2612.07058v1) · [계산기와 검증 방법](rectangular-permanents/README.md#reproduce)

## 연구 목록

| 연구 | 핵심 질문 | 원고 |
| --- | --- | --- |
| [에르되시 811번 · 균형 색칠에서 만나는 무지개 삼각형과 사각형](erdos-811/rainbow-cycles.ko.md) | 두 순환의 공통 꼭짓점으로 쓸 수 있는 점은 몇 개일까? 두 순환이 서로 떨어져 있을 때도 일곱 색을 모두 다르게 쓸 수 있을까? | [영문 논문 12쪽](erdos-811/rainbow-cycles.pdf) · [TeX](erdos-811/rainbow-cycles.tex) · [한국어 원본](erdos-811/Erdos811-RainbowCycles.ko.pdf) |
| [에르되시 811번 · 균형 조건을 완화한 일곱 색 색칠](erdos-811/README.ko.md) | 각 색의 차수가 조금씩 달라도 한 꼭짓점을 공유하는 무지개 삼각형과 사각형이 몇 쌍이나 존재할까? | [한국어 PDF](erdos-811/Erdos811-Core6_222224.ko.pdf) · [검증 기록](erdos-811/README.ko.md) |
| [초등 아벨 2군 덧셈표의 횡단선 수와 약수](transversal-divisibility/README.md) | 순환 유형별 횡단선 수에서 2의 거듭제곱과 홀수 인수를 얼마나 보장할 수 있을까? | [PDF](transversal-divisibility/transversal-divisibility.pdf) · [TeX](transversal-divisibility/main.tex) |
| [단면의 합을 지정한 직사각 배열의 퍼머넌트](rectangular-permanents/README.md) | 여분의 열이 생기거나 여분의 좌표를 여러 축에 나누면 최댓값은 어떻게 달라질까? | [PDF](rectangular-permanents/rectangular-permanents.pdf) · [TeX](rectangular-permanents/main.tex) |
| [가중 정확 덮개와 라틴 정사각형의 횡단선](cover-extrema/README.md) | 각 행에 두 칸만 남겨 두면 횡단선을 최대 몇 개까지 보존할 수 있을까? | [PDF](cover-extrema/cover-extrema.pdf) · [TeX](cover-extrema/note.tex) |
| [가중 정확 덮개 부록](cover-extrema/addendum/README.md) | 덧셈표의 대각선을 보존하면 횡단선 수의 상한이 어떻게 달라질까? 정점이 6개인 그래프에서는 어떤 간선 색칠이 최적일까? | [PDF](cover-extrema/addendum/cover-update.pdf) · [TeX](cover-extrema/addendum/addendum.tex) |
| [덧셈표의 대각선 전환 블록 배치](#덧셈표에서-전환-블록을-동시에-몇-개까지-놓을-수-있을까) | 최소 전환 크기를 알아도 기존 상한에 도달할 수 없는 차수가 있을까? | [PDF](cover-extrema/diagonal-packing/diagonal-packing.pdf) · [TeX](cover-extrema/diagonal-packing/packing.tex) |
| [국소적 장애에서 얻은 보조정리](transferable-lemmas/README.md) | 가능한 국소적 변경이 모두 막히면 전체 구조에 어떤 제약이 생길까? | [PDF](transferable-lemmas/transferable-lemmas.pdf) · [TeX](transferable-lemmas/lemmas.tex) |
| ↳ [3절 · 전환 블록 엔진](#전환-블록-엔진) | 자원을 한 번씩 쓰려면 누가 함께 바꿔야 할까? | [발췌본](transferable-lemmas/switch_blocks/switch-blocks.pdf) · [Python](transferable-lemmas/switch_blocks/engine.py) · [TeX](transferable-lemmas/switch_blocks/main.tex) |
| [팬케이크 정렬](pancake-sorting/README.md) | 앞에서부터 몇 장씩 뒤집어 정렬할 때, 최악의 경우에 대한 점근적 상한의 계수 $4/3$을 일정한 양만큼 낮출 수 있을까? | [PDF](pancake-sorting/paper/pancake-bound.pdf) · [TeX](pancake-sorting/paper/main.tex) |

원고와 발췌본, 부록은 모두 연구 초안입니다. 팬케이크 정렬의 상한에 관한 증명은 독립적인 검토가 남아 있습니다. 보조정리와 후속 연구는 각각 가정을 따로 명시하며, 팬케이크 정렬의 상한이 성립한다고 가정하지 않습니다.

## 전환 블록 엔진

[보조정리 노트 3절](transferable-lemmas/README.md#switch-blocks-in-section-3)에서 전환 블록의 구조와 상한을 다룹니다. [가중 정확 덮개 원고](cover-extrema/README.md)와 [두 쪽 발췌본](transferable-lemmas/switch_blocks/switch-blocks.pdf)은 같은 증명을 보조정리 2.1과 따름정리 2.2로 싣습니다.

**[보조정리 3.2](transferable-lemmas/switch_blocks/lemma.tex)는 주어진 배치에서 함께 바꿔야 할 사람을 찾습니다.** 기본 배치에서 모든 자원을 정확히 한 번씩 쓰고, 각자 기본안과 크기가 같은 대체안이 하나씩 있다고 합시다. 함께 바꿔야 하는 최소 묶음은 유일합니다. 묶음이 $b$개이면 가능한 배치는 정확히 $2^b$개입니다.

예를 들어 여섯 명에게 근무 시간대 A–F를 하나씩 배정합니다. 다음 코드는 `transferable-lemmas/` 폴더에서 실행합니다.

```python
from switch_blocks import decompose

plan = decompose([
    ({"A"}, {"B"}), ({"B"}, {"A"}),
    ({"C"}, {"D"}), ({"D"}, {"E"}), ({"E"}, {"C"}),
    ({"F"}, {"E"}),
], resources="ABCDEF")

print([sorted(block) for block in plan.blocks])  # [[0, 1], [2, 3, 4]]
print(sorted(plan.fixed), plan.count)            # [5] 4
```

0·1번은 근무를 맞바꾸고, 2·3·4번은 순환해서 바꿀 수 있습니다. 5번이 옮기면 F가 비므로 5번은 고정입니다. 두 묶음 중 어느 쪽을 바꿀지 독립적으로 정하면 원래 배치를 포함해 근무표가 네 개 나옵니다.

**[따름정리 3.3](transferable-lemmas/switch_blocks/bound.tex)은 여러 배치에 공통으로 적용할 상한을 줍니다.** 한 번에 적어도 $g$명이 바뀌어야 한다면 `count_bound(n, g)`로 상한을 계산합니다. 독립적인 묶음 수가 $b_0$개 이하라는 제약도 있으면 `count_bound(n, g, b0)`를 씁니다. 예를 들어 6차 라틴 정사각형에서는 $g=3$만 쓰면 상한이 4개지만, 두 묶음이 공존할 수 없으므로 $b_0=1$을 넣어 2개로 좁힙니다. [사용법과 검증 예제](transferable-lemmas/switch_blocks/README.md)에는 확률 계산, 덧셈표와 간선 색칠의 적용 방법도 있습니다.

같은 조건을 만족하면 장애 시 대체 배치, 시험 시간표, 함께 배포하거나 되돌릴 변경 묶음에도 적용할 수 있습니다. 여분이 하나만 있어도 독립성이 깨질 수 있습니다. 예를 들어 두 사람이 같은 빈 시간대를 대체안으로 갖는다면, 한 명씩은 옮길 수 있지만 동시에 옮길 수는 없습니다. 원래 배치까지 가능한 근무표는 세 개입니다.

## 한 문제에서 다음 문제로

**[에르되시 811번의 무지개 순환 연구 6절](erdos-811/rainbow-cycles.ko.md)**에서는 순열의 순환 방향을 뒤집어도 삼각형에 필요한 색과 금지되는 색의 목록이 같습니다. 전환 블록을 이용해 각 순환에서 두 방향 중 작은 값을 더하고, 별도 프로그램으로 모든 방향을 직접 대입한 결과와 대조합니다.

**[횡단선 수의 약수](transversal-divisibility/README.md)**를 구할 때는 각 행의 한 비트를 정해 놓으면 열과 기호가 만드는 순환 하나가 전환 블록 하나가 됩니다. 행 조건을 다시 연결하면 여러 블록이 한 연결 성분으로 묶입니다. 성분이 많으면 독립적인 선택에서 2의 인수가 많이 생깁니다. 성분이 적으면 큰 성분 하나의 칸에 표시를 해 두고, 그 표시를 보존하는 대칭을 세어 추가 인수를 얻습니다.

**팬케이크 정렬 원고 7절**에서는 세 가지 변경이 각각 가능한 위상 세 개 중 많아야 하나를 배제합니다. 모든 선택을 막으려면 세 제약이 같은 선에 작용하면서 서로 다른 위상을 하나씩 배제해야 합니다.

**보조정리 노트 1–4절**에서는 한 선택만 남겨 두었을 때 이를 완성하는 방법이 많아야 하나인 문제로 시야를 넓힙니다. 특히 모든 자원을 정확히 한 번씩 덮는 문제에서 각 참여자에게 두 가지 선택지가 있으면, 선택을 함께 바꿔야 하는 참여자들을 묶을 수 있습니다. 서로 다른 묶음은 독립적으로 바꿀 수 있습니다.

**가중 정확 덮개 원고 2–3절**에서는 라틴 정사각형의 한 칸을 고르는 일을 열 하나와 기호 하나를 고르는 일로 봅니다. 모든 행과 열, 기호를 정확히 한 번씩 쓰면 횡단선(transversal)이 됩니다. 한 횡단선에서 다른 횡단선으로 바꾸려면 적어도 세 행을 바꿔야 합니다.

정사각형 자체와 각 행에 남기는 두 칸을 모두 자유롭게 정할 때, 원고 3절이 제시하는 횡단선 수의 최댓값은 다음과 같습니다.

| 차수 $n$ | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 이상 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 최대 횡단선 수 | 0 | 2 | 2 | 2 | **2** | 4 | 4 | $2^{\lfloor n/3\rfloor}$ |

6차에서는 세 행씩 두 묶음을 독립적으로 바꿀 수 없어 최댓값이 2에 머뭅니다. [검증 결과](cover-extrema/checked.txt)에는 2–6차의 축약 라틴 정사각형 9,470개를 모두 조사한 기록과 3–15차의 구성 예가 있습니다. 9–12차는 차수별로 한 방진을 고정하고 각 행에 남길 두 칸을 자유롭게 바꿔 가며 최댓값을 구했습니다. 차례대로 8, 8, 8, 16개였습니다.

**[가중 정확 덮개 원고 5–6절](rectangular-permanents/README.md)**에서는 쓰지 않고 남겨도 되는 자원이 생깁니다. 이제 행들이 순환하며 자원을 교환할 수도 있고, 한 행에서 시작한 교환이 빈 자원에 도달해 끝날 수도 있습니다. 이 두 경우가 직사각 행렬의 퍼머넌트 최댓값을 구하는 공식으로 이어집니다.

### 가중 정확 덮개 부록에서 달라진 점

[부록](cover-extrema/addendum/cover-update.pdf)은 원고 4절과 7절의 두 문제를 다룹니다. 1쪽에서 선행연구와의 관계를 정리하고, 2–3쪽에서 다음 결과를 도출합니다.

- **대각선을 보존하는 덧셈표**에서 각 행에 대각선 한 칸과 다른 한 칸을 남깁니다. 109를 법으로 하는 덧셈표에 Nedev의 균형 집합 하한을 적용하면 한 번에 바꿔야 하는 행 수의 하한이 8에서 9로 올라갑니다. 기존 횡단선 수의 상한은 8,192개였고, 부록은 **정확한 최댓값이 4,096개**임을 보입니다.
- **정점이 6개인 정규 그래프**에서 간선별 색 선택 확률에 상한을 두고, 올바르게 색칠될 확률의 최댓값을 차수 2–5에 대해 구합니다. 각 간선에 두 색을 같은 확률로 허용하면 **4차와 5차 모두** 기존 개수 상한 8에서 **정확한 최댓값 4**를 얻습니다.

[부록의 검증 결과](cover-extrema/addendum/results.txt)에는 127 이하의 모든 홀수 소수에 대한 균형집합의 최소 크기와 예시가 있습니다. 19 이하에서는 공집합을 제외한 모든 부분집합을 직접 조사해 교차 검증했습니다.

### 덧셈표에서 전환 블록을 동시에 몇 개까지 놓을 수 있을까?

[후속 원고](cover-extrema/diagonal-packing/README.md)는 각 행에 대각선과 다른 한 칸을 남길 때 **127 이하의 홀수 소수 30개 모두**에서 횡단선 수와 가중 성공 확률의 최댓값을 구합니다. 아래 다섯 차수에서 부록 명제 2.1의 일반 상한이 낮아집니다.

| 차수 | 47 | 73 | 79 | 83 | 89 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 부록의 일반 상한 | 64 | 512 | 512 | 1,024 | 2,048 |
| 부록에서 계산한 최소 크기를 적용한 상한 | 32 | 512 | 256 | 512 | 512 |
| **정확한 최댓값** | **32** | **256** | **256** | **512** | **512** |

**73차**에서는 전환 한 번에 적어도 8행이 필요합니다. 아홉 블록이 들어가려면 그중 여덟 블록이 정확히 8행씩이어야 합니다. 좌표를 바꿔 첫 블록을 고정하고 가능한 배치 24,430개를 모두 검사했습니다. 남은 9행에서 추가로 전환할 수 있는 경우는 없었습니다. 실제로 여덟 블록을 독립적으로 바꿀 수 있는 [배치](cover-extrema/diagonal-packing/cycles.txt)가 있으므로 최댓값은 256개입니다.

**37차**에서는 횡단선 수가 32개로 유지됩니다. 다섯 블록을 모두 7행씩 만들 수 없어, 대각선을 선택할 확률이 1/2보다 크고 1보다 작을 때는 성공 확률의 상한이 낮아집니다. 최적 블록 크기는 7, 7, 7, 7, 8입니다.

[원고 4쪽](cover-extrema/diagonal-packing/diagonal-packing.pdf#page=4)은 소수 13개에 대해 모든 양의 차원에서 최댓값을 구합니다. 이 중 7개는 기존 본문과 부록에서 다뤘습니다. 이번에는 직선에서 한 점을 남기는 구성으로 19와 41을, 두 점을 남기는 구성으로 7, 23, 83, 101을 추가했습니다.

[Nedev와 Quas(2008) 6절](https://web.uvic.ca/~aquas/papers/paper31.pdf#page=7)은 650 이하 소수의 최소 균형 집합 크기를 이미 보고했습니다. 위 다섯 차수 중 47, 79, 83, 89에서는 이 값을 대입하면 상한이 낮아지고, 이번 배치로 그 상한에 도달함을 보였습니다. 73에서는 최소 크기를 알아도 상한이 512로 남아 별도의 배치 검사가 필요했습니다. [문헌 대조표](cover-extrema/diagonal-packing/literature.md)에 선행 결과와 이번 연구의 범위를 구분했습니다. 독립적인 검토가 남아 있는 연구 초안입니다.

## 검증과 빌드

저장소 최상위 폴더에서 실행합니다. 계산 검증에는 Python 3.10 이상과 GNU Make가 필요합니다. 팬케이크 정렬 검증에는 C++17 컴파일러와 Z3도 필요합니다. 에르되시 811번의 한국어 원본 두 편은 그대로 보존합니다. 무지개 순환 영문판과 직사각 퍼머넌트 원고는 pdfLaTeX로 빌드합니다. 직사각 퍼머넌트는 공개본을 보존하기 위해 결과를 `build/rectangular-permanents.pdf`에 저장합니다. 나머지 원고는 XeLaTeX를 사용합니다.

| 연구 | 계산 검증 | PDF 빌드 | 검증 자료 |
| --- | --- | --- | --- |
| 에르되시 811번 · 무지개 순환 | `make check-811` | `make rainbow-cycles` | [예외점 검증](erdos-811/verify_811_fan_59.py) · [전수 대조](erdos-811/replay.py) · [기대 출력](erdos-811/cycles-checked.txt) |
| 에르되시 811번 · Core6_222224 | `make check-811` | [원본 PDF](erdos-811/Erdos811-Core6_222224.ko.pdf) | [정수 검증기](erdos-811/verify_811_c3_c4.py) · [수치 검증](erdos-811/check_bounds.py) · [기대 출력](erdos-811/checked.txt) |
| 횡단선 수의 약수 | `make check-divisibility` | `make divisibility` | [검증 코드](transversal-divisibility/check.py) · [32차 자료](transversal-divisibility/order32.tsv) · [기대 출력](transversal-divisibility/checked.txt) |
| 직사각 행렬의 퍼머넌트 | `make check-rectangular` | `make rectangular` | [계산기](rectangular-permanents/one_spare.py) · [기대 출력](rectangular-permanents/checked.txt) |
| 팬케이크 정렬 | `make check-pancake` | `make paper` | [검증 범위](pancake-sorting/VERIFICATION.md) |
| 보조정리 | `make check-notes` | `make notes` | [기존 검사](transferable-lemmas/sample-output.txt) · [전환 블록 검사](transferable-lemmas/switch_blocks/checked.txt) |
| ↳ 3절 · 전환 블록 엔진 | `make check-switches` | `make switches` | [직접 열거](transferable-lemmas/switch_blocks/check.py) · [응용 검증](cover-extrema/check_switches.py) · [응용 기대 출력](cover-extrema/switches.txt) |
| 가중 정확 덮개 | `make check-cover` | `make cover` | [전환 블록과 퍼머넌트 검사를 포함한 전체 검사](cover-extrema/README.md#reproduce) |
| 가중 정확 덮개 부록 | `make check-cover-update` | `make cover-update` | [기대 출력](cover-extrema/addendum/results.txt) |
| 덧셈표의 대각선 전환 블록 배치 | `make check-packing` | `make packing` | [배치 검증](cover-extrema/diagonal-packing/check.py) · [고차원 구성](cover-extrema/diagonal-packing/lift.py) · [기대 출력](cover-extrema/diagonal-packing/checked.txt) |
| **전체** | **`make check`** | **`make docs`** | [설치 안내](README.md#reproduce-the-computations) |

검증 코드는 유한한 사례와 일부 논리적 함의를 확인합니다. 각 원고의 일반적인 결론에는 본문의 수학적 논증이 필요합니다.
