# GST-225 승온 중 결정화 시뮬레이션

[실행 노트북](GST225_Kato_Spatial_WF99.ipynb) · [모델 입력](gst225_parameters.json) · [Kato 관측값](kato_observations.csv) · [정량 검증](validation/README.md) · [결과 보드](board/README.md) · [3D KMC](#3d-kmc)

비정질 GST-225를 301.15 K에서 600 K까지 가열했을 때 cubic과 trigonal 결정상이 언제 나타나는지 계산한다. 비등온 마스터 방정식으로 핵이 처음으로 임계 크기를 넘는 빈도를 구하고, 공간 제약을 둔 운동학적 몬테카를로(KMC)로 각 핵의 성장과 소멸을 추적한다.

## Kato 연속 승온 결과

네 가지 승온 속도에서 시드 701–703을 사용한 **12회 모두 cubic이 먼저 검출됐다.** 11회에서는 trigonal도 검출됐다. 2.5 K/s의 시드 703에서는 600 K까지 cubic이 남았다. 냉각 후 잔류 여부는 이 계산으로 판단할 수 없다.

| 승온 속도 (K/s) | cubic 실험 (K) | cubic 모델 (K) | trigonal 실험 (K) | trigonal 모델 (K) |
|---:|---:|---:|---:|---:|
| 0.6 | 424.15 | 419.95 | 533.15 | 538.75 |
| 1.1 | 431.15 | 424.35 | 565.15 | 551.95 |
| 1.6 | 435.15 | 429.15 | 570.15 | 550.75 |
| 2.5 | 447.15 | 431.15 | 575.15 | 546.15, 581.15, 미검출 |

실험값은 Kato 논문 표 1의 첫 XRD 피크 온도다. 모델은 2초마다 전체 부피 분율을 읽어 1% 이상이 된 첫 온도를 기록했다. 세 시드 모두 검출된 경우 중앙값을, 하나라도 미검출이면 시드별 결과를 표시했다. 실제 XRD 검출 문턱은 알려져 있지 않다.

[상별 요약](results/2e972c0b8668/summary.csv) · [시드별 검출](results/2e972c0b8668/seed_onsets.csv) · [검출 문턱의 영향](results/2e972c0b8668/threshold_sensitivity.csv) · [사건 시각과 2초 판독 비교](results/2e972c0b8668/clocks.csv)

![승온 속도별 첫 XRD 피크와 모델 검출 온도](results/2e972c0b8668/kato_comparison.png)

0.6 K/s의 첫 cubic 검출은 비정질 쪽 속도 배율을 보정할 때 사용했다. 2.5 K/s는 같은 논문에서 가져온 추가 비교 조건이다. [후속 검증](validation/README.md)에서는 기존 12회와 추가 57회를 함께 검토했다. Li와 Luong의 계단식 승온 조건 세 가지에서는 모델이 실험보다 네 단계(20 K) 일찍 cubic을 검출했다. 두 결정상의 공존 구간도 충분히 재현하지 못했다.

## 실행 방법

Linux 또는 WSL에서 Python 3.11과 C++17을 지원하는 GNU `g++`를 준비한다. 영상을 다시 만들 때는 libx264를 지원하는 FFmpeg도 필요하다. 노트북이 있는 폴더에서 다음 명령을 실행한다.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install numpy scipy matplotlib ipython ipykernel jupyterlab
jupyter lab GST225_Kato_Spatial_WF99.ipynb
```

노트북의 셀을 위에서부터 실행하면 포함된 C++ 코드를 `.build/`에 컴파일한다. 기본값인 `recalculate=False`에서는 입력과 커널, 승온별 마스터 방정식 파일, 실행 기록의 해시가 일치하면 저장된 계산을 재사용한다. 요약표와 그림은 다시 생성한다. Python 수식을 바꾸거나 처음부터 계산하려면 16절에서 `recalculate=True`로 설정한다. 동시 실행 수는 기본 5개이며 `workers`로 조절한다.

입력 JSON의 SHA-256 앞 12자리가 [결과 폴더](results/2e972c0b8668/) 이름이다. `provenance`에는 입력을 만들 때 참고한 파일의 이름과 해시가 남아 있다. 실행에 필요한 물성과 관측값은 JSON에 포함돼 있다.

## 3D KMC

[![같은 64³ 격자에서 본 내부와 성장 중인 상, 상분율](board/kato_3d.gif)](board/kato_3d.mp4)

[MP4](board/kato_3d.mp4) · [단계별 3D 그림](board/kato_3d_stages.png) · [202개 프레임의 시각과 상분율](board/kato_3d.csv) · [원본 3D 배열](results/2e972c0b8668/r06_s701.volumes.npz)

0.6 K/s로 승온한 시드 701의 KMC 상태 202개를 시간순으로 표시했다. 처음부터 끝까지 동일한 주기 경계 이동을 적용해 계면 성장에 처음 진입한 C 핵을 상자 중앙에 놓았다. 상자의 크기와 상분율은 그대로다.

- **왼쪽**은 앞쪽 1/8을 열어 본 정육면체다. 노출된 복셀은 비정질·cubic·trigonal의 실제 점유 비율로 혼색한다.
- **가운데**는 성장 중인 상이 해당 복셀의 50% 이상을 차지한 위치만 표시한다. 여러 깊이의 복셀이 겹쳐 보이므로 화면에서 보이는 면적과 체적분율은 다르다.
- **오른쪽**은 전체 262,144개 복셀에서 부분 점유까지 합한 체적분율이다. 그래프는 해당 상이 0.1%에 도달한 때부터의 시간이고, 상단 시각과 하단 막대는 301.15 K에서 시작한 전체 승온 기준이다.

| 성장하는 상 | 표시한 온도 (K) | 전체 승온에서의 시각 (s) | 10% → 90% |
|---|---:|---:|---:|
| Cubic | 410.819–434.782 | 182.781232–222.719431 | 10.228 s |
| Trigonal | 518.222–518.244 | 361.786439–361.823028 | 16.188 ms |

각 전환은 전체 분율이 0.1%, 1%, 2%, …, 99%, 99.9%에 처음 도달한 시점의 101개 상태로 구성된다. 두 전환 사이의 139.07초는 생략했다. 화면 사이에 가상 구조를 보간하지 않았다. 재생 속도와 실제 전환 속도는 다르다.

### 3D 영상 다시 만들기

저장소 전체를 내려받고 이 폴더에서 Python 3.11, NumPy, Pillow, C++17 컴파일러와 libx264를 지원하는 FFmpeg를 사용한다. [렌더링 코드](board/render_3d.py)는 [기존 가상 물질 렌더러](../../example-results/kmc/render.py)의 카메라와 조명을 그대로 사용한다. 전체 부피, 원래 단면 및 전환 소요 시간을 대조한 후 GIF, MP4, CSV와 보드용 PNG를 만든다.

```bash
python3 -m pip install numpy pillow
python3 board/render_3d.py
```

## 2D 단면

[핵 중심 단면](results/2e972c0b8668/nucleus_sections.png) · [전환 영상](results/2e972c0b8668/kato_spatial.mp4) · [3D 배열](results/2e972c0b8668/r06_s701.volumes.npz) · [시점별 온도와 분율](results/2e972c0b8668/section_clock.csv) · [부피와 사건 검산](results/2e972c0b8668/audit.csv)

주기 경계를 적용한 64³ 격자의 한 변은 약 41.18 nm다. 영상은 0.6 K/s, 시드 701에서 처음 계면 성장으로 넘어간 trigonal 핵을 지나는 단면을 보여 준다. 두 화면은 각 상이 0.1%에 이른 때부터의 경과 시간을 표시한다. 왼쪽은 초, 오른쪽은 밀리초이며 프레임 간 실제 시간은 일정하지 않다.

3D 배열의 `bc` 축 순서는 (관측 시점, x, y, z, 상)이다. 마지막 축의 두 값은 cubic(B)과 trigonal(C) 분율이며 비정질(A) 분율은 `1 − B − C`다. `status` 열은 차례로 시간(s), 온도(K), 관측 기준 상(0은 B, 1은 C), 전체 B 분율, 전체 C 분율이다.
