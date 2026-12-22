# GST-225 · 성장확률과 Wilson–Frenkel 계면 KMC

[**실행 노트북**](GST225_Growth_Probability_WF_KMC.ipynb) · [**입력 JSON**](gst225_parameters.json) · [수식 보드와 셀 대조표](board/README.md) · [검산 결과](checks/README.md)

비정질 GST-225(A)에서 cubic(B)과 trigonal(C)의 생성과 성장을 추적한다. WF99는 **핵이 처음 임계 크기를 넘는 순간**, **계면 성장으로 넘어가는 순간**, **시료의 상분율이 관측 기준을 넘는 순간**을 따로 계산한다.

## 실행하기

Linux 또는 WSL에서 Python 3.11 이상과 C++17 컴파일러를 준비한다. 노트북이 접촉면 탐색과 이진 합 트리 코드를 컴파일하므로 셸에서 `c++ --version`이 동작해야 한다. 계산에 필요한 파일은 이 폴더의 노트북과 JSON 두 개다.

```bash
git clone https://github.com/ISIF-3/two-step-nucleation-3d-ca.git
cd two-step-nucleation-3d-ca/kmc/wf99
python3 -m venv .venv
source .venv/bin/activate
python -m pip install jupyterlab ipykernel numpy scipy matplotlib
python -m jupyterlab GST225_Growth_Probability_WF_KMC.ipynb
```

**Kernel → Restart Kernel and Run All Cells**를 선택한다. 입력을 바꿀 때도 처음부터 실행한다. 매번 `results/<실행시각>/`에 입력 사본 `inputs.json`, 인계 크기 검산표 `limits.csv`, 시드별 `run_0_s*.json`과 그림 `overview_0.png`를 저장한다.

| 기본 실행 | 설정 |
|---|---|
| 물성과 열이력 | 비정질 GST-225, 301.15 K에서 0.6 K/s로 연속 승온, 목표 600 K |
| 계산 규모 | ME 상한 M = 600, 64³ 주기 격자, 복셀당 266.463 Å³, 시드 701·702·703 |
| 핵의 성장 인계 | `growth.handoff = "probability"`, `growth.p_min = 0.99` |
| 계면속도 | `growth.speed = "WF"`, 비정질 배율 `alpha_A = 1.0` |
| 관측과 종료 | 2초마다 판독, 처음으로 cubic 분율이 1% 이상인 프레임에서 해당 시드 종료 |

**600 K까지 계속하려면** JSON의 `observation`에서 `"stop_at": "B"`를 `"stop_at": null`로 바꾼다. 2초는 분율을 읽는 간격이다. KMC는 그 사이에 발생하는 사건 시각을 따로 계산한다. 기본 설정으로는 승온 후 유지나 냉각 후 잔류를 판정할 수 없다.

## 계산 구조

```mermaid
flowchart TD
    T["온도 이력과 GST 물성"] --> ME["이전 구간의 클러스터 수밀도를 이어서 적분"]
    ME --> J["경로별 첫 임계 통과량과 남은 모상 부피"]
    J --> N["새 핵에 ID와 위치 부여"]
    N --> S["원자 부착과 이탈로 크기 갱신"]
    S --> Q{"임계 크기 초과 및 성장확률 99% 이상?"}
    Q -->|아직 작음| S
    S -->|단량체로 복귀| D["핵 소멸과 위치 해제"]
    Q -->|인계| H["3D 격자에 부피 배정"]
    T --> W["Wilson–Frenkel 계면속도"]
    H --> F["접촉면별 이동률과 이진 합 트리"]
    W --> F
    F --> E["핵생성, 원자 이동, 계면 이동, 다음 열 경계 중 가장 이른 사건"]
    J --> E
    S --> E
    E --> X["위치, 소유자, 상분율 갱신"]
    X --> B["새 cubic의 생성 시각부터 내부 trigonal 핵생성 계산"]
    B --> J
    X --> F
```

- **핵의 등록**은 열이력을 따라 계산한 마스터 방정식의 최초 임계 통과량을 이용한다. A에서 B, 순수 C, 혼합핵이 생기는 경로와 새 B 안에서 독립 C가 생기는 경로를 구분한다.
- **성장 인계**는 현재 온도에서 핵이 단량체로 돌아가기 전에 M에 도달할 확률로 결정한다. 매 열 구간에서 경로별 확률을 갱신하고 기준을 만족하는 최소 크기를 구한다. 99%는 시험 기준이다. 인계할 때 별도 난수를 뽑지 않는다.
- **계면 이동**은 출발상의 확산계수와 점프 거리, 생성상의 원자 부피, 구동력과 곡률을 사용한다. 순속도의 부호가 이동 방향을 정한다. 고체 B→C에 Wilson–Frenkel 식을 적용하는 것은 검증이 필요한 가정이다.

[3쪽 구조도](board/GST225_equation_board_WF99_A4_page3.pdf) · [전체 A4 3장](board/GST225_equation_board_WF99_A4_3_borderless.pdf) · [한 장짜리 보드](board/GST225_equation_board_WF99_EN.pdf)

## 같은 물성으로 두 성장 규칙 비교하기

인계와 속도는 독립적으로 바꿀 수 있다. 한 항목만 바꾸면 그 항목의 효과를 비교할 수 있다.

| JSON 키 | WF99 | 이전 규칙 재현 |
|---|---|---|
| `growth.handoff` | `"probability"` | `"multiple"`과 `ca.handoff_multiplier = 2` |
| `growth.speed` | `"WF"` | `"drift"` |

기본 입력은 비정질 배율 1을 사용한다. [비교표](checks/onset64.csv)의 `alpha_A = 5e-6`은 같은 실험에 맞췄던 별도 대조군이다. `ca.face_cfl`은 시간 분할 CA용이며 계면 KMC의 시계에는 사용하지 않는다.

**기본 실행 결과**는 시드 순서대로 339.55, 338.35, 339.55 K에서 첫 cubic 1% 이상을 기록했다. [시드별 판독과 실제 통과 시각](checks/README.md)에서 차이를 확인할 수 있다. [기존 32³ 지도](../map/README.md)는 별도 입력과 이전 규칙으로 계산했다.
