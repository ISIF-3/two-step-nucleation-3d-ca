# Two-step nucleation · Master equation → 3D KMC

열처리 중에 준안정상 B가 언제 생기고, 얼마나 남고, 어떤 조건에서 안정상 C로 바뀌는지 계산한다. 마스터 방정식으로 열이력에 따른 핵의 출현을 구하고, 3D KMC로 계면의 이동과 상분율 변화를 추적한다.

[**WF99 노트북**](kmc/wf99/GST225_Growth_Probability_WF_KMC.ipynb) · [GST-225 입력](kmc/wf99/gst225_parameters.json) · [실행 방법](kmc/wf99/README.md) · [수식 보드 PDF](kmc/wf99/board/GST225_equation_board_WF99_A4_3_borderless.pdf) · [검산 결과](kmc/wf99/checks/README.md)

<a id="virtual-kmc"></a>

## 가상 물질 · 3D KMC로 본 두 단계 성장

회청색 모상 A에서 금색 준안정상 B가 자라고, B 안에서 청록색 안정상 C가 생긴다. 왼쪽은 상자 내부, 가운데는 성장 중인 상, 오른쪽은 전체 상자의 부피분율이다.

### 600 K 등온

![가상 물질의 600 K 등온 KMC 성장과 상분율](example-results/kmc/isothermal.gif)

### 300 K에서 600 K까지 60초 승온 후 유지

![승온 후 600 K에서 진행되는 가상 물질의 KMC 성장과 상분율](example-results/kmc/ramp_hold.gif)

두 영상은 **32³ 격자 · 한 변 20.6 nm · 시드 225**로 계산한 예시다. 위쪽 시계는 열처리 시작부터의 누적 시간이다. 두 전환 사이의 대기 구간은 생략했고, 오른쪽 그래프에서 A→B는 µs, B→C는 ms 단위로 확대했다.

[계산 조건과 재현 코드](example-results/kmc/README.md) · [등온 프레임 CSV](example-results/kmc/isothermal.csv) · [승온 프레임 CSV](example-results/kmc/ramp_hold.csv) · [450·550·600 K 결과](example-results/kmc/stage_fractions.csv)

## GST-225 · WF99 기본 계산

GST-225에서는 A가 비정질, B가 cubic, C가 trigonal이다. 기본 노트북은 64³ 격자에서 301.15 K부터 0.6 K/s로 승온한다. 2초마다 분율을 읽고 cubic이 처음 1% 이상으로 관측되면 해당 시드의 계산을 종료한다.

[시드별 결과와 첫 통과 시각](kmc/wf99/checks/README.md) · [600 K까지 계산하는 방법](kmc/wf99/README.md)

## 핵의 등록과 계면 성장

핵이 임계 크기를 넘으면 위치와 ID를 부여한다. 현재 온도에서 핵이 1원자로 줄기 전에 600원자에 먼저 도달할 확률이 **99% 이상**이면 계면 성장으로 넘긴다. 이후 Wilson–Frenkel 식으로 계면속도를 계산한다.

[![핵 등록, 성장확률, 계면속도와 KMC 사건을 연결한 WF99 구조도](kmc/wf99/board/WF99_page3.png)](kmc/wf99/board/GST225_equation_board_WF99_A4_page3.pdf)

[수식과 코드 셀 대조표](kmc/wf99/board/README.md) · [A4 3장](kmc/wf99/board/GST225_equation_board_WF99_A4_3_borderless.pdf) · [교체용 3쪽](kmc/wf99/board/GST225_equation_board_WF99_A4_page3.pdf) · [전체 보드 한 장](kmc/wf99/board/GST225_equation_board_WF99_EN.pdf)

---

[이전 모델과 계산 기록](archive/README.md)
