# Tennessee Eastman Process 센서 이상 탐지

정상 공정의 센서 관계를 회귀 모델로 학습하고, **실제값과 예측값의 차이**로 공정 이상을 탐지한 머신러닝 프로젝트입니다. Tennessee Eastman Process(TEP)의 52개 공정 변수에 대해 Random Forest와 XGBoost를 비교하고, 임계값을 조정해 탐지 성능을 평가했습니다.

> 핵심 결과: `xmeas_18`을 상관관계가 높은 `xmeas_19`, `xmv_9`로 예측한 Random Forest 모델에서 **F1 0.8754**, **Recall 0.8963**을 기록했습니다.

## 프로젝트 요약

| 항목 | 내용 |
|---|---|
| 목표 | 정상 공정 패턴에서 벗어난 센서 상태를 예측 오차로 탐지 |
| 데이터 | Tennessee Eastman Process CSV |
| 모델 | `RandomForestRegressor`, `XGBoostRegressor` |
| 핵심 지표 | F1-score, Recall, Precision, ROC-AUC |
| 결과물 | 분석 노트북, 센서별 탐지 모델, Streamlit 추론 앱 |

## 문제 정의

공정 이상은 단일 센서값만으로 판단하기 어렵습니다. 이 프로젝트에서는 정상 상태에서 센서 사이에 형성되는 관계를 모델이 학습하도록 한 뒤, 특정 센서의 실제 측정값이 모델 예측에서 크게 벗어나는지를 확인했습니다.

```text
정상 데이터로 센서값 예측 모델 학습
        ↓
정상 테스트 데이터의 예측 오차 분포 계산
        ↓
percentile 기반 threshold 선택
        ↓
고장 테스트 데이터에서 prediction_error > threshold 여부 판정
```

계산식은 다음과 같습니다.

```text
prediction_error = |actual - predicted|
anomaly_score    = prediction_error / threshold

anomaly_score > 1  → ANOMALY
anomaly_score ≤ 1  → NORMAL
```

TEP 데이터의 고장 주입 시점을 반영해 평가용 실제 라벨은 아래 기준으로 정의했습니다.

```text
sample <= 160                      → normal
sample > 160 and faultNumber > 0  → anomaly
```

## 데이터와 접근 방법

데이터는 Kaggle의 [Tennessee Eastman Process CSV](https://www.kaggle.com/datasets/afrniomelo/tep-csv)를 사용했습니다.

| 데이터 | 역할 |
|---|---|
| `TEP_FaultFree_Training.csv` | 정상 패턴 학습 |
| `TEP_FaultFree_Testing.csv` | 예측 오차 기반 threshold 산정 |
| `TEP_Faulty_Training.csv` | EDA 및 고장 패턴 확인 |
| `TEP_Faulty_Testing.csv` | 최종 이상 탐지 평가 |

주요 변수는 공정 측정값 `xmeas_1`~`xmeas_41`, 조작 변수 `xmv_1`~`xmv_11`이며, `faultNumber`, `simulationRun`, `sample`을 메타 정보로 사용했습니다.

분석은 다음 순서로 진행했습니다.

1. 데이터 타입, 결측치, 분포 및 변수 간 상관관계 탐색
2. 정상 학습 데이터로 센서별 회귀 모델 학습
3. Random Forest와 XGBoost의 센서 예측 성능 비교
4. 정상 테스트 오차의 percentile을 후보 threshold로 탐색
5. 고장 테스트 데이터에서 Accuracy, Precision, Recall, F1, ROC-AUC 평가
6. 전체 변수 모델과 EDA 기반 축소 변수 모델 비교

## 주요 결과

최종 EDA 기반 Random Forest 모델의 결과입니다.

| 지표 | 결과 |
|---|---:|
| Target sensor | `xmeas_18` |
| Input features | `xmeas_19`, `xmv_9` |
| Threshold percentile | 91 |
| Threshold | 0.027403 |
| Accuracy | 0.787302 |
| Precision | 0.855389 |
| Recall | 0.896288 |
| **F1-score** | **0.875361** |
| ROC-AUC | 0.759377 |

모든 변수를 그대로 사용하는 것보다 EDA에서 확인한 관계를 바탕으로 입력 변수를 축소했을 때 이상 탐지 F1-score가 개선되었습니다. 이는 센서 예측력이 높은 모델이 항상 최상의 이상 탐지 모델은 아니며, **정상 상태에서 안정적인 관계를 유지하는 변수 조합과 threshold 선택이 중요하다**는 점을 보여줍니다.

## Streamlit 앱

`streamlit_app.py`는 학습된 센서별 모델을 이용해 선택한 행을 진단합니다.

- 예측 대상 센서와 분석 행 선택
- 실제값, 예측값, 예측 오차 및 threshold 확인
- anomaly score와 정상/이상 판정 표시
- 실제 고장 라벨과 예측 결과 비교
- 단일 행 진단 결과 CSV 다운로드

> 데이터셋과 학습 모델은 용량 문제로 Git 저장소에 포함하지 않습니다. 앱 실행 전 아래 준비 과정이 필요합니다.

## 실행 방법

### 1. 환경 구성

Python 3.10 환경을 권장합니다.

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. 데이터 준비

Kaggle에서 데이터를 내려받아 프로젝트 실행 환경의 `dataset` 디렉터리에 배치합니다. 전체 원본 데이터는 수 GB이므로 충분한 디스크와 메모리가 필요합니다.

```text
dataset/
├── TEP_FaultFree_Training.csv
├── TEP_FaultFree_Testing.csv
├── TEP_Faulty_Training.csv
└── TEP_Faulty_Testing.csv
```

### 3. 분석 재현

Jupyter에서 `TEP-Regression-Anomaly-Detection.ipynb`를 열고 셀을 순서대로 실행합니다. 노트북은 EDA, 모델 학습, threshold 탐색, 성능 비교 과정을 포함합니다.

### 4. 웹앱 실행

노트북에서 생성한 `randomforest_<sensor>.pkl` 파일과 `randomforest_threshold_results.csv`를 `model` 디렉터리에 준비한 후 실행합니다.

```bash
streamlit run streamlit_app.py
```

기본 접속 주소는 `http://localhost:8501`입니다.

## 저장소 구조

```text
.
├── TEP-Regression-Anomaly-Detection.ipynb  # 전체 분석 및 모델링
├── streamlit_app.py                        # 단일 센서 이상 진단 앱
├── requirements.txt                        # Python 의존성
├── build_report_reordered.py               # 분석 보고서 생성 보조 스크립트
└── README.md
```

아래 항목은 로컬에서 생성되거나 별도로 내려받는 대용량 산출물이며 `.gitignore`로 제외됩니다.

```text
dataset/  # 원본 TEP CSV
model/    # 학습 모델 및 threshold 결과
report/   # EDA/분석 보고서와 차트
```

## 기술 스택

- Python, pandas
- scikit-learn, XGBoost, joblib
- Jupyter Notebook
- Streamlit

## 한계와 개선 방향

- 고장 주입 이후를 모두 이상으로 간주하므로 고장별 전파 지연을 세밀하게 반영하지 못합니다.
- percentile threshold는 이해하기 쉽지만 공정 조건 변화에 따라 재조정이 필요합니다.
- 현재 평가는 단일 시점 중심입니다. 연속 구간, 이동 평균, 변화율을 함께 사용하면 순간 노이즈를 줄일 수 있습니다.
- 모델과 원본 데이터가 저장소에 포함되지 않아 웹앱 실행 전 별도 준비가 필요합니다.
- 후속 과제로 고장 유형별 성능 분석, 시계열 모델 비교, 모델 아티팩트 자동 다운로드를 고려할 수 있습니다.

## 참고

- [Tennessee Eastman Process CSV — Kaggle](https://www.kaggle.com/datasets/afrniomelo/tep-csv)
- Downs, J. J., & Vogel, E. F. (1993). *A plant-wide industrial process control problem*. Computers & Chemical Engineering, 17(3), 245–255.
