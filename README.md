# TEP Sensor Anomaly Detection

Tennessee Eastman Process(TEP) CSV 데이터를 사용한 센서 예측 기반 이상탐지 프로젝트입니다. 정상 공정 데이터로 센서값 예측 모델을 학습하고, 실제값과 예측값의 차이를 anomaly score로 사용하여 고장 상태를 탐지합니다.

배포 주소: [http://minsworkspace.ddns.net:18501/](http://minsworkspace.ddns.net:18501/)

## 1. 프로젝트 개요

본 프로젝트는 TEP 공정 데이터의 정상 상태 패턴을 학습한 뒤, 고장 테스트 데이터에서 예측 오차가 threshold를 초과하는지 확인하여 이상 여부를 판단합니다.

기본 이상탐지 로직은 다음과 같습니다.

```text
prediction_error = abs(actual_value - predicted_value)
anomaly_score = prediction_error / threshold

prediction_error > threshold  -> anomaly
prediction_error <= threshold -> normal
```

최종 Streamlit 웹앱에서는 사용자가 센서를 선택하고, faulty test 데이터의 특정 row를 선택하면 해당 센서를 제외한 나머지 변수가 자동 입력됩니다. 이후 저장된 모델을 이용해 예측값, 실제값, 예측 오차, threshold, 오류 가능도, 정상/이상 판정 결과를 출력합니다.

## 2. 사용 데이터

데이터셋: Kaggle Tennessee Eastman Process CSV  
출처: https://www.kaggle.com/datasets/afrniomelo/tep-csv

| 파일명 | 설명 | 사용 목적 |
|---|---|---|
| `TEP_FaultFree_Training.csv` | 정상 상태 학습 데이터 | 모델 학습 |
| `TEP_FaultFree_Testing.csv` | 정상 상태 테스트 데이터 | threshold 설정 |
| `TEP_Faulty_Training.csv` | 고장 포함 학습 데이터 | EDA 및 고장 패턴 참고 |
| `TEP_Faulty_Testing.csv` | 고장 포함 테스트 데이터 | 최종 이상탐지 평가 및 웹앱 테스트 |

주요 컬럼은 다음과 같습니다.

| 컬럼 | 설명 |
|---|---|
| `faultNumber` | 고장 번호. `0`은 정상, `1~20`은 고장 유형 |
| `simulationRun` | 시뮬레이션 실행 번호 |
| `sample` | 시간 샘플 번호 |
| `xmeas_*` | 공정 센서 측정값 |
| `xmv_*` | 조작 변수 |

faulty testing 데이터의 실제 이상 라벨은 다음 기준으로 생성했습니다.

```text
sample <= 160                       -> normal
sample > 160 and faultNumber > 0    -> anomaly
```

## 3. 모델 요약

사용한 모델은 다음과 같습니다.

| 모델 | 목적 |
|---|---|
| `RandomForestRegressor` | 센서값 예측 기반 baseline 이상탐지 |
| `XGBoostRegressor` | RandomForest와 성능 비교 |

RandomForest 전체 feature 모델과 EDA 기반 축소 feature 모델을 비교한 결과, EDA에서 확인한 상관관계를 반영한 모델이 이상탐지 성능에서 더 좋은 결과를 보였습니다.

최종 EDA 기반 RandomForest 결과:

| 항목 | 값 |
|---|---:|
| Target sensor | `xmeas_18` |
| Input features | `xmeas_19`, `xmv_9` |
| Threshold 기준 | 정상 test 예측 오차의 91 percentile |
| Threshold | `0.027403` |
| Accuracy | `0.787302` |
| Precision | `0.855389` |
| Recall | `0.896288` |
| F1-score | `0.875361` |
| ROC-AUC | `0.759377` |

## 4. 웹앱 기능

Streamlit 앱 파일: `streamlit_app.py`

주요 기능:

- 예측 대상 센서 선택
- faulty test CSV 데이터 메모리 로드
- row index 선택
- 선택 센서를 제외한 나머지 feature 자동 입력
- 저장된 `randomforest_<sensor>.pkl` 모델 로드
- 실제값, 예측값, 예측오차, threshold 출력
- anomaly score 및 오류 가능도 표시
- 실제 라벨과 예측 결과 비교
- 결과 CSV 다운로드

## 5. 프로젝트 구조

```text
mlproject/
├─ dataset/
│  ├─ TEP_FaultFree_Training.csv
│  ├─ TEP_FaultFree_Testing.csv
│  ├─ TEP_Faulty_Training.csv
│  └─ TEP_Faulty_Testing.csv
│
├─ model/
│  ├─ best_randomforest_info.pkl
│  ├─ randomforest_threshold_results.csv
│  ├─ randomforest_xmeas_*.pkl
│  └─ randomforest_xmv_*.pkl
│
├─ report/
│  ├─ RandomForest_Analysis_Report.md
│  ├─ TEP_머신러닝_산출물_20260621_그래프포함_순서수정.docx
│  ├─ charts/
│  └─ *.html
│
├─ streamlit_app.py
├─ requirements.txt
├─ Dockerfile.streamlit
├─ docker-compose.streamlit.yml
├─ docker-compose.service-snippet.yml
├─ STREAMLIT_DEPLOY.md
├─ TEP-Regression-Anomaly-Detection.ipynb
└─ README.md
```

## 6. 주요 파일 설명

| 파일/폴더 | 설명 |
|---|---|
| `streamlit_app.py` | Streamlit 기반 이상탐지 웹앱 |
| `requirements.txt` | Python 의존성 목록 |
| `Dockerfile.streamlit` | Streamlit 앱 컨테이너 이미지 빌드 파일 |
| `docker-compose.streamlit.yml` | Streamlit 단독 실행용 compose 파일 |
| `docker-compose.service-snippet.yml` | 기존 compose에 붙여 넣기 위한 서비스 정의 |
| `STREAMLIT_DEPLOY.md` | Streamlit 실행 및 배포 명령어 정리 |
| `TEP-Regression-Anomaly-Detection.ipynb` | 모델 학습, 평가, 결과 정리 노트북 |
| `model/randomforest_threshold_results.csv` | 센서별 threshold 및 이상탐지 성능 결과 |
| `model/best_randomforest_info.pkl` | 최종 RandomForest 모델 정보 |
| `model/randomforest_xmeas_*.pkl` | 센서별 RandomForest 학습 모델 |
| `report/RandomForest_Analysis_Report.md` | RandomForest 분석 리포트 |
| `report/*.html` | YData Profiling 기반 EDA 리포트 |

## 7. 사용 라이브러리 및 버전

로컬 개발 환경 기준:

| 항목 | 버전 |
|---|---|
| Python | `3.10.6` |
| pandas | `2.3.3` |
| scikit-learn | `1.7.2` |
| joblib | `1.5.3` |
| xgboost | `3.2.0` |
| streamlit | `requirements.txt` 설치 필요 |

`requirements.txt`:

```text
pandas
scikit-learn
joblib
xgboost
streamlit
```

## 8. 로컬 실행 방법

패키지 설치:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Streamlit 실행:

```powershell
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

접속:

```text
http://localhost:8501
```

## 9. Docker 실행 방법

단독 compose 실행:

```bash
docker compose -f docker-compose.streamlit.yml up --build -d
```

컨테이너 로그 확인:

```bash
docker logs -f tep-streamlit
```

접속:

```text
http://minsworkspace.ddns.net:18501/
```

## 10. Docker Compose 서비스 예시

기존 compose 파일의 `services:` 아래에 다음 서비스를 추가할 수 있습니다.

```yaml
tep-streamlit:
  build:
    context: .
    dockerfile: Dockerfile.streamlit
  container_name: tep-streamlit
  ports:
    - "18501:8501"
  volumes:
    - ./dataset:/app/dataset:ro
    - ./model:/app/model:ro
  environment:
    STREAMLIT_SERVER_HEADLESS: "true"
    STREAMLIT_BROWSER_GATHER_USAGE_STATS: "false"
  restart: unless-stopped
```

## 11. 주의사항

- `TEP_Faulty_Testing.csv`는 약 3.6GB로 매우 큽니다.
- Streamlit 앱에서는 기본적으로 일부 행만 먼저 로드하도록 구성되어 있습니다.
- 전체 파일을 로드하려면 서버 메모리가 충분해야 합니다.
- 모델 파일과 threshold CSV는 `/app/model` 경로에 있어야 합니다.
- 데이터 파일은 `/app/dataset` 경로에 있어야 합니다.

