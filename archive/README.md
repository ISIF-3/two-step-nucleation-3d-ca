# 이전 모델과 계산 기록

[최신 WF99 모델](../README.md) · [WF99 실행 방법](../kmc/wf99/README.md)

기존 계산을 다시 실행할 수 있도록 노트북과 입력 파일은 원래 위치에 보존했다.

| 계산 | 노트북과 입력 | 결과 |
|---|---|---|
| 가상 물질 · 256³ 시간 분할 CA | [노트북](../Two_Step_Nucleation_3D_CA.ipynb) · [입력](../parameters.json) | [실행 방법과 결과](virtual-ca.md) · [202개 궤적](../sweep-study/README.md) |
| GST-225 · 32³ KMC와 시간 분할 CA | [노트북](../kmc/Two_Step_Nucleation_KMC_3D_CA.ipynb) · [입력](../kmc/gst225_parameters.json) | [모델 구조](../kmc/README.md) · [잔류 지도](../kmc/map/README.md) |

## GST-225 · 32³ KMC와 시간 분할 CA 비교

[**GST-225 잔류 지도와 비교 결과**](../kmc/map/README.md) · [시드별 비교 그림](../kmc/map/gst225_kmc_ca_seed_composition.png) · [재현 코드](../kmc/map/reproduce.py)

![GST-225 300–600 K 잔류 지도](../kmc/map/gst225_kmc_ca_map_means.png)

[모델 구조와 수식](../kmc/README.md) · [실행 노트북](../kmc/Two_Step_Nucleation_KMC_3D_CA.ipynb) · [GST 물성 및 설정](../kmc/gst225_parameters.json) · [두 열이력의 시드별 비교](../kmc/pilot/readout_by_seed.csv)

위 지도는 임계 원자 수의 2배에서 공간 성장을 시작하고 원자 부착·이탈에 따른 반지름 변화로 속도를 계산한 기록이다. 이 결과를 재현할 때는 `kmc/`의 노트북과 같은 경로의 JSON을 함께 사용한다.
