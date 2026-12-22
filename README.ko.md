# 수학 연구 노트

[English](README.md) · [검증 방법](#검증과-빌드) · [GitHub Actions](https://github.com/ckw1140/pancake/actions/workflows/check.yml)

팬케이크 정렬 문제를 연구하다 얻은 아이디어가 다른 문제로 어떻게 이어졌는지 기록합니다. 각 연구의 질문과 결과, 증명에 필요한 가정, 직접 재현할 수 있는 계산을 함께 정리합니다. 원고와 연구별 상세 안내는 영어로 작성되어 있습니다.

## 연구 목록

| 연구 | 핵심 질문 | 원고 |
| --- | --- | --- |
| [가중 정확 덮개와 라틴 정사각형의 횡단선](cover-extrema/README.md) | 각 행에 두 칸만 남겨 두면 횡단선을 최대 몇 개까지 보존할 수 있을까? | [PDF](cover-extrema/cover-extrema.pdf) · [TeX](cover-extrema/note.tex) |
| [가중 정확 덮개 부록](cover-extrema/addendum/README.md) | 덧셈표의 대각선을 보존하면 횡단선 수의 상한이 어떻게 달라질까? 정점이 6개인 그래프에서는 어떤 간선 색칠이 최적일까? | [PDF](cover-extrema/addendum/cover-update.pdf) · [TeX](cover-extrema/addendum/addendum.tex) |
| [국소적 장애에서 얻은 보조정리](transferable-lemmas/README.md) | 가능한 국소적 변경이 모두 막히면 전체 구조에 어떤 제약이 생길까? | [PDF](transferable-lemmas/transferable-lemmas.pdf) · [TeX](transferable-lemmas/lemmas.tex) |
| [팬케이크 정렬](pancake-sorting/README.md) | 앞에서부터 몇 장씩 뒤집어 정렬할 때, 최악의 경우에 대한 점근적 상한의 계수 $4/3$을 일정한 양만큼 낮출 수 있을까? | [PDF](pancake-sorting/paper/pancake-bound.pdf) · [TeX](pancake-sorting/paper/main.tex) |

세 편의 원고와 부록은 모두 연구 초안입니다. 팬케이크 정렬의 상한에 관한 증명은 독립적인 검토가 남아 있습니다. 보조정리와 후속 연구는 각각 가정을 따로 명시하며, 팬케이크 정렬의 상한이 성립한다고 가정하지 않습니다.

## 한 문제에서 다음 문제로

**팬케이크 정렬 원고 7절**에서는 세 가지 변경이 각각 가능한 위상 세 개 중 많아야 하나를 배제합니다. 모든 선택을 막으려면 세 제약이 같은 선에 작용하면서 서로 다른 위상을 하나씩 배제해야 합니다.

**보조정리 노트 1–4절**에서는 한 선택만 남겨 두었을 때 이를 완성하는 방법이 많아야 하나인 문제로 시야를 넓힙니다. 특히 모든 자원을 정확히 한 번씩 덮는 문제에서 각 참여자에게 두 가지 선택지가 있으면, 선택을 함께 바꿔야 하는 참여자들을 묶을 수 있습니다. 서로 다른 묶음은 독립적으로 바꿀 수 있습니다.

**가중 정확 덮개 원고 2–3절**에서는 라틴 정사각형의 한 칸을 고르는 일을 열 하나와 기호 하나를 고르는 일로 봅니다. 모든 행과 열, 기호를 정확히 한 번씩 쓰면 횡단선(transversal)이 됩니다. 한 횡단선에서 다른 횡단선으로 바꾸려면 적어도 세 행을 바꿔야 합니다.

정사각형 자체와 각 행에 남기는 두 칸을 모두 자유롭게 정할 때, 원고 3절이 제시하는 횡단선 수의 최댓값은 다음과 같습니다.

| 차수 $n$ | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 이상 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 최대 횡단선 수 | 0 | 2 | 2 | 2 | **2** | 4 | 4 | $2^{\lfloor n/3\rfloor}$ |

6차에서는 세 행씩 두 묶음을 독립적으로 바꿀 수 없어 최댓값이 2에 머뭅니다. [검증 결과](cover-extrema/checked.txt)에는 2차부터 6차까지의 축약 라틴 정사각형 9,470개를 모두 조사한 기록과 8차까지의 구성 예가 있습니다.

### 가중 정확 덮개 부록에서 달라진 점

[부록](cover-extrema/addendum/cover-update.pdf)은 원고 4절과 7절의 두 문제를 다룹니다. 1쪽에서 선행연구와의 관계를 정리하고, 2–3쪽에서 다음 결과를 도출합니다.

- **대각선을 보존하는 덧셈표**에서 각 행에 대각선 한 칸과 다른 한 칸을 남깁니다. 109를 법으로 하는 덧셈표에 Nedev의 균형 집합 하한을 적용하면 한 번에 바꿔야 하는 행 수의 하한이 8에서 9로 올라갑니다. 기존 횡단선 수의 상한은 8,192개였고, 부록은 **정확한 최댓값이 4,096개**임을 보입니다.
- **정점이 6개인 정규 그래프**에서 간선별 색 선택 확률에 상한을 두고, 올바르게 색칠될 확률의 최댓값을 차수 2–5에 대해 구합니다. 차수가 4이고 각 간선에 두 색을 같은 확률로 허용하면, 기존 개수 상한 8에서 **정확한 최댓값 4**를 얻습니다.

## 검증과 빌드

저장소 최상위 폴더에서 실행합니다. 계산 검증에는 Python 3.10 이상과 GNU Make가 필요합니다. 팬케이크 정렬 검증에는 C++17 컴파일러와 Z3도 필요합니다. PDF를 다시 만들 때는 XeLaTeX를 사용합니다.

| 연구 | 계산 검증 | PDF 빌드 | 검증 자료 |
| --- | --- | --- | --- |
| 팬케이크 정렬 | `make check-pancake` | `make paper` | [검증 범위](pancake-sorting/VERIFICATION.md) |
| 보조정리 | `make check-notes` | `make notes` | [기대 출력](transferable-lemmas/sample-output.txt) |
| 가중 정확 덮개 | `make check-cover` | `make cover` | [기대 출력](cover-extrema/checked.txt) |
| 가중 정확 덮개 부록 | `make check-cover-update` | `make cover-update` | [기대 출력](cover-extrema/addendum/results.txt) |
| **전체** | **`make check`** | **`make docs`** | [설치 안내](README.md#reproduce-the-computations) |

검증 코드는 유한한 사례와 일부 논리적 함의를 확인합니다. 각 원고의 일반적인 결론에는 본문의 수학적 논증이 필요합니다.
