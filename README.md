# GST-225 · Two-step nucleation and spatial KMC

[**화이트보드 · 모델과 결과 5쪽**](kmc/prototype/board/GST225_spatial_WF99_A4_5_with_results.pdf) · [수식 보드 3쪽](kmc/prototype/board/GST225_spatial_WF99_A4_3_borderless.pdf) · [실행 노트북](kmc/prototype/GST225_Kato_Spatial_WF99.ipynb) · [전체 검증 69건](kmc/prototype/validation/README.md)

**비정질 GST에서 cubic이 먼저 생기고, 어느 조건에서 trigonal로 바뀌는가?** 이 브랜치는 공간 제약을 반영한 WF99 모델로 핵의 생성, 수축, 소멸과 계면 성장을 추적한다. Kato의 연속 승온 조건에서 12회 모두 cubic이 먼저 검출됐고, 11회는 600 K까지 trigonal도 검출됐다.

## 3D KMC · GST-225의 두 단계 전환

[![GST-225 정육면체 내부, 성장하는 결정상과 전체 상분율을 동기화한 3D 영상](kmc/prototype/board/kato_3d.gif)](kmc/prototype/board/kato_3d.mp4)

**0.6 K/s · 시드 701 · 64³ · 한 변 41.18 nm**　왼쪽은 앞쪽 1/8을 열어 본 시료 내부, 가운데는 성장 중인 결정상, 오른쪽은 전체 격자의 상분율이다. 회색은 비정질(A), 파랑은 cubic(B), 주황은 trigonal(C)이다.

이 시드에서 **10%에서 90%까지** cubic은 **10.23초**, trigonal은 **16.19밀리초**가 걸렸다. 아래 막대는 전체 승온 중 현재 위치다. 각 전환을 분율 기준으로 확대해 재생하고, 두 구간 사이의 139.07초는 건너뛴다.

[3D MP4](kmc/prototype/board/kato_3d.mp4) · [단계별 3D 그림](kmc/prototype/board/kato_3d_stages.png) · [프레임별 시각과 분율](kmc/prototype/board/kato_3d.csv) · [같은 계산의 2D 단면](kmc/prototype/board/kato_preview.gif) · [표시 규칙과 재현](kmc/prototype/README.md#3d-kmc)

## 핵에서 상분율까지

1. **핵의 첫 출현**　비등온 마스터 방정식은 온도가 바뀌어도 아직 등록되지 않은 클러스터 분포를 이어서 계산한다. 임계 경계를 처음 넘은 핵을 경로별로 집계한다.
2. **공간 점유**　등록할 공간이 있으면 핵은 그 순간부터 여러 복셀의 일부를 차지할 수 있다. 다른 핵과 접촉하면 남은 공간을 다시 검사한다. 수축할 때는 자신의 점유분만 돌려준다.
3. **성장 인계**　현재 온도에서 고립된 핵이 단량체로 돌아가기 전에 600원자에 도달할 확률이 99% 이상이면 해당 계면을 Wilson–Frenkel 성장 규칙으로 넘긴다. 인계 순간에 상분율은 연속이다.

[수식 번호와 노트북 절 대응표](kmc/prototype/board/README.md) · [입력 물성](kmc/prototype/gst225_parameters.json) · [온도별 임계 크기와 인계 크기](kmc/prototype/results/2e972c0b8668/thermal_inputs.csv) · [실행 방법](kmc/prototype/README.md)

## 실험과 얼마나 맞았나

| 관측 조건 | 결과 | 판정 기준 |
|---|---|---|
| Kato 연속 승온, cubic | 12/12회가 실험 온도 ±20 K 이내, 평균 절대오차 8.07 K | 4개 승온 속도 × 3개 시드 |
| Kato 연속 승온, trigonal | 8/12회가 ±20 K 이내, 검출된 11회의 평균 절대오차 17.04 K | 2.5 K/s의 한 시드는 600 K까지 미검출 |
| Li 두 칩과 Luong 계단식 승온 | 세 이력 모두 cubic이 실험보다 20 K 먼저 나타남 | 5 K 간격의 유지 단계 4개 차이 |
| Luong의 상 공존 | 9개 관측 단계 중 4개에서 세 시드 모두 일치 | 실험의 573.15 K 공존 단계에서 모델은 이미 trigonal로 전환 |

Kato의 0.6 K/s 첫 cubic 검출은 비정질 쪽 부착 빈도 배율을 정할 때 사용했다. 이 실험에는 보정에 쓴 점이 포함된다. 모델의 검출 기준은 2초 간격으로 읽은 첫 1%이며 실제 XRD 검출 문턱은 알려져 있지 않다. 승온 종료 때 cubic이 남은 한 사례만으로 냉각 후 장기 잔류를 판단할 수 없다.

[![Kato 승온 속도별 실험과 검출 결과](kmc/prototype/validation/summary/kato.png)](kmc/prototype/validation/summary/ramp.csv)

## 결과와 재현

**본 비교 54건**에는 Kato 기준 12건, 시료 크기 대조 24건, 온도 간격 대조 6건, 추가 시드 3건, Li·Luong 9건이 포함된다. 승온 이력이 불분명한 Mio·Wu **참고 계산 15건**은 등온 유지 종료를 가정했다. 판독기 재현 시험은 69건에서 제외했다.

| 찾는 자료 | 파일 |
|---|---|
| Kato 실험과 모델 | [실험표](kmc/prototype/kato_observations.csv) · [시드별 첫 검출](kmc/prototype/results/2e972c0b8668/seed_onsets.csv) · [전체 분율 이력](kmc/prototype/results/2e972c0b8668/phase_histories.png) · [핵별 소멸과 인계](kmc/prototype/results/2e972c0b8668/trigonal_fates.png) |
| 외부 실험과 대조 계산 | [문헌 관측값](kmc/prototype/validation/observations.csv) · [검증 보고서](kmc/prototype/validation/README.md) · [요약표와 그래프](kmc/prototype/validation/summary/) |
| 재분석 가능한 원자료 | [기준 계산 12건](kmc/prototype/results/2e972c0b8668/) · [추가 계산과 검산용 압축 파일](kmc/prototype/validation/archives/) · [사건과 부피 검산](kmc/prototype/validation/summary/audit.csv) |

저장된 궤적에서 표와 그림을 다시 만들려면 Linux 또는 WSL에서 Python 3.11 이상과 NumPy, Matplotlib를 준비한 뒤 아래 명령을 실행한다. 이 명령은 저장된 결과를 풀어 검산하며 KMC 시뮬레이션을 새로 시작하지 않는다.

```bash
git clone --branch prototype --single-branch https://github.com/ISIF-3/two-step-nucleation-3d-ca.git
cd two-step-nucleation-3d-ca
bash kmc/prototype/validation/reproduce.sh
```

[기존 WF99 모델과 가상 물질 예시](https://github.com/ISIF-3/two-step-nucleation-3d-ca/tree/main) · [이전 CA 자료](archive/README.md)
