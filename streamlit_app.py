import math
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "dataset"
MODEL_DIR = BASE_DIR / "model"
FAULTY_TEST_PATH = DATA_DIR / "TEP_Faulty_Testing.csv"
THRESHOLD_PATH = MODEL_DIR / "randomforest_threshold_results.csv"

META_COLUMNS = ["faultNumber", "simulationRun", "sample"]


st.set_page_config(
    page_title="TEP Sensor Anomaly Detection",
    page_icon="",
    layout="wide",
)


@st.cache_data(show_spinner=False)
def get_available_sensors() -> list[str]:
    model_paths = sorted(MODEL_DIR.glob("randomforest_*.pkl"))
    sensors = []
    for path in model_paths:
        sensor = path.stem.replace("randomforest_", "", 1)
        if sensor.startswith("xmeas_"):
            sensors.append(sensor)
    return sensors


@st.cache_data(show_spinner="threshold 결과를 불러오는 중입니다.")
def load_threshold_results() -> pd.DataFrame:
    if not THRESHOLD_PATH.exists():
        return pd.DataFrame()
    return pd.read_csv(THRESHOLD_PATH)


@st.cache_data(show_spinner="faulty test 데이터를 메모리에 불러오는 중입니다.")
def load_faulty_data(nrows: int | None) -> pd.DataFrame:
    read_kwargs = {}
    if nrows:
        read_kwargs["nrows"] = nrows
    return pd.read_csv(FAULTY_TEST_PATH, **read_kwargs)


@st.cache_resource(show_spinner=False)
def load_model(sensor: str):
    model_path = MODEL_DIR / f"randomforest_{sensor}.pkl"
    if not model_path.exists():
        raise FileNotFoundError(f"모델 파일을 찾을 수 없습니다: {model_path}")
    return joblib.load(model_path)


def best_threshold_for_sensor(threshold_df: pd.DataFrame, sensor: str) -> dict:
    sensor_df = threshold_df[threshold_df["sensor"] == sensor].copy()
    if sensor_df.empty:
        return {
            "threshold": None,
            "percentile": None,
            "accuracy": None,
            "precision": None,
            "recall": None,
            "f1": None,
            "roc_auc": None,
            "r2": None,
        }
    row = sensor_df.sort_values("f1", ascending=False).iloc[0]
    return row.to_dict()


def sigmoid_probability(error_ratio: float) -> float:
    # Threshold(error_ratio=1.0)을 50% 기준점으로 보는 표시용 확률입니다.
    return 1.0 / (1.0 + math.exp(-4.0 * (error_ratio - 1.0)))


def true_anomaly_label(row: pd.Series) -> int:
    if "faultNumber" not in row or "sample" not in row:
        return 0
    return int((row["faultNumber"] > 0) and (row["sample"] > 160))


def result_badge(is_anomaly: bool) -> str:
    return "ANOMALY" if is_anomaly else "NORMAL"


st.title("TEP Sensor Anomaly Detection")
st.caption("저장된 RandomForest 센서 예측 모델로 faulty test 데이터의 특정 row를 이상탐지합니다.")

if not FAULTY_TEST_PATH.exists():
    st.error(f"faulty test 파일을 찾을 수 없습니다: {FAULTY_TEST_PATH}")
    st.stop()

if not MODEL_DIR.exists():
    st.error(f"model 폴더를 찾을 수 없습니다: {MODEL_DIR}")
    st.stop()

sensors = get_available_sensors()
if not sensors:
    st.error("사용 가능한 randomforest_xmeas_*.pkl 모델이 없습니다.")
    st.stop()

threshold_df = load_threshold_results()

with st.sidebar:
    st.header("설정")

    default_sensor = "xmeas_18" if "xmeas_18" in sensors else sensors[0]
    sensor = st.selectbox(
        "예측 대상 센서",
        sensors,
        index=sensors.index(default_sensor),
        help="선택한 센서는 y가 되고, 해당 센서를 제외한 나머지 변수가 모델 입력 X로 사용됩니다.",
    )

    load_mode = st.radio(
        "데이터 로드 범위",
        ["빠른 테스트: 앞 960,000행", "가볍게: 앞 100,000행", "전체 파일"],
        index=0,
        help="전체 파일은 약 9,600,000행이라 서버 메모리에 따라 오래 걸릴 수 있습니다.",
    )
    nrows_map = {
        "가볍게: 앞 100,000행": 100_000,
        "빠른 테스트: 앞 960,000행": 960_000,
        "전체 파일": None,
    }
    nrows = nrows_map[load_mode]

    st.divider()
    st.caption("Threshold 선택")
    threshold_info = best_threshold_for_sensor(threshold_df, sensor)
    default_threshold = threshold_info.get("threshold")
    if default_threshold is None or pd.isna(default_threshold):
        threshold = st.number_input("Threshold", value=1.0, min_value=0.0)
        threshold_percentile = None
    else:
        threshold = st.number_input(
            "Threshold",
            value=float(default_threshold),
            min_value=0.0,
            format="%.6f",
        )
        threshold_percentile = threshold_info.get("percentile")

faulty_df = load_faulty_data(nrows)
sensor_columns = [col for col in faulty_df.columns if col.startswith("xmeas_") or col.startswith("xmv_")]

if sensor not in faulty_df.columns:
    st.error(f"선택한 센서가 데이터에 없습니다: {sensor}")
    st.stop()

model = load_model(sensor)

feature_columns = list(getattr(model, "feature_names_in_", []))
if not feature_columns:
    feature_columns = [col for col in sensor_columns if col != sensor]

missing_features = [col for col in feature_columns if col not in faulty_df.columns]
if missing_features:
    st.error(f"모델 입력에 필요한 컬럼이 데이터에 없습니다: {missing_features}")
    st.stop()

st.subheader("1. 데이터 선택")
left, right = st.columns([2, 1])

with left:
    st.write(
        f"로드된 데이터: **{len(faulty_df):,}행**, "
        f"컬럼: **{len(faulty_df.columns)}개**"
    )
    preview_cols = META_COLUMNS + [sensor] + [c for c in feature_columns[:5] if c not in META_COLUMNS]
    preview_cols = [c for c in preview_cols if c in faulty_df.columns]
    st.dataframe(faulty_df[preview_cols].head(20), use_container_width=True)

with right:
    max_index = len(faulty_df) - 1
    row_index = st.number_input(
        "분석할 row index",
        min_value=0,
        max_value=max_index,
        value=min(160, max_index),
        step=1,
    )
    selected_row = faulty_df.iloc[int(row_index)]
    st.write("선택 row 메타정보")
    meta_view = {col: selected_row[col] for col in META_COLUMNS if col in faulty_df.columns}
    st.json(meta_view)

st.subheader("2. 자동 입력 및 예측")

X = pd.DataFrame([selected_row[feature_columns].to_dict()], columns=feature_columns)
actual_value = float(selected_row[sensor])
predicted_value = float(model.predict(X)[0])
prediction_error = abs(actual_value - predicted_value)
error_ratio = prediction_error / threshold if threshold > 0 else float("inf")
anomaly_probability = sigmoid_probability(error_ratio) if math.isfinite(error_ratio) else 1.0
is_anomaly = prediction_error > threshold
true_label = true_anomaly_label(selected_row)

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Actual", f"{actual_value:.6f}")
m2.metric("Predicted", f"{predicted_value:.6f}")
m3.metric("Prediction Error", f"{prediction_error:.6f}")
m4.metric("Threshold", f"{threshold:.6f}")
m5.metric("오류 가능도", f"{anomaly_probability * 100:.2f}%")

if is_anomaly:
    st.error(f"예측 결과: {result_badge(is_anomaly)}")
else:
    st.success(f"예측 결과: {result_badge(is_anomaly)}")

detail_cols = st.columns(3)
with detail_cols[0]:
    st.write("Anomaly Score")
    st.progress(min(float(error_ratio), 3.0) / 3.0)
    st.caption(f"error / threshold = {error_ratio:.4f}")

with detail_cols[1]:
    st.write("실제 라벨")
    if true_label == 1:
        st.warning("faultNumber > 0 and sample > 160: 실제 이상 구간")
    else:
        st.info("정상 구간 또는 고장 주입 전 구간")

with detail_cols[2]:
    st.write("Threshold 정보")
    if threshold_percentile is not None and not pd.isna(threshold_percentile):
        st.caption(f"선택 기준: {threshold_percentile:.1f} percentile")
    if threshold_info.get("f1") is not None and not pd.isna(threshold_info.get("f1")):
        st.caption(
            "저장 성능: "
            f"F1={threshold_info['f1']:.4f}, "
            f"Recall={threshold_info['recall']:.4f}, "
            f"Precision={threshold_info['precision']:.4f}"
        )

st.subheader("3. 모델 입력값")
st.caption("선택한 센서를 제외한 나머지 변수가 자동 입력됩니다.")
st.dataframe(X.T.rename(columns={0: "input_value"}), use_container_width=True, height=420)

st.subheader("4. 결과 요약")
summary = pd.DataFrame(
    [
        {
            "sensor": sensor,
            "row_index": int(row_index),
            "actual_value": actual_value,
            "predicted_value": predicted_value,
            "prediction_error": prediction_error,
            "threshold": threshold,
            "anomaly_score": error_ratio,
            "error_probability_percent": anomaly_probability * 100,
            "prediction_result": result_badge(is_anomaly),
            "true_label": true_label,
        }
    ]
)
st.dataframe(summary, use_container_width=True)

st.download_button(
    "결과 CSV 다운로드",
    summary.to_csv(index=False).encode("utf-8-sig"),
    file_name=f"tep_detection_{sensor}_row_{int(row_index)}.csv",
    mime="text/csv",
)

