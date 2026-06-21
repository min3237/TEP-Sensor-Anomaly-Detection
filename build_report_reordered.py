from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


OUT = r"report\TEP_머신러닝_산출물_20260621_그래프포함_순서수정.docx"


def style_run(run, size=10, bold=False):
    run.font.name = "Malgun Gothic"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Malgun Gothic")
    run.font.size = Pt(size)
    run.bold = bold


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell(cell, text, bold=False, align=None, size=9):
    cell.text = ""
    p = cell.paragraphs[0]
    if align:
        p.alignment = align
    run = p.add_run(str(text))
    style_run(run, size=size, bold=bold)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def add_table(doc, rows, cols, widths=None, header=True):
    table = doc.add_table(rows=rows, cols=cols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    if widths:
        for row in table.rows:
            for i, width in enumerate(widths):
                row.cells[i].width = Inches(width)
    if header:
        for cell in table.rows[0].cells:
            shade(cell, "D9D9D9")
    return table


def add_text(doc, text, size=10, bold=False, align=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    if align:
        p.alignment = align
    run = p.add_run(text)
    style_run(run, size=size, bold=bold)
    return p


def add_bullet(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.12)
    p.paragraph_format.first_line_indent = Inches(-0.12)
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run("○ " + text)
    style_run(run, size=10)


def setup_doc():
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.8)
    section.right_margin = Inches(0.8)

    styles = doc.styles
    styles["Normal"].font.name = "Malgun Gothic"
    styles["Normal"]._element.rPr.rFonts.set(qn("w:eastAsia"), "Malgun Gothic")
    styles["Normal"].font.size = Pt(10)

    for name, size in [("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 11)]:
        st = styles[name]
        st.font.name = "Malgun Gothic"
        st._element.rPr.rFonts.set(qn("w:eastAsia"), "Malgun Gothic")
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0, 0, 0)
    return doc


def add_cover(doc):
    add_text(doc, "2026년도 Tennessee Eastman Process 데이터셋 분석 과제", 14, True, WD_ALIGN_PARAGRAPH.CENTER)
    add_text(doc, "AI개발 수행내역서", 20, True, WD_ALIGN_PARAGRAPH.CENTER)
    table = add_table(doc, 2, 2, [1.4, 4.9], header=False)
    set_cell(table.cell(0, 0), "과제명", True, WD_ALIGN_PARAGRAPH.CENTER)
    set_cell(table.cell(0, 1), "TEP Sensor Anomaly Detection")
    set_cell(table.cell(1, 0), "담당자", True, WD_ALIGN_PARAGRAPH.CENTER)
    set_cell(table.cell(1, 1), "안민영")
    for row in table.rows:
        shade(row.cells[0], "EDEDED")
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(260)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("2026년   6 월 21 일")
    style_run(run, 12)
    doc.add_page_break()


def add_intro(doc):
    add_text(doc, "AI개발 수행내용", 14, True)
    add_text(doc, "사업과제 : Tennessee Eastman Process 센서 데이터 기반 이상탐지 모델 개발")
    add_text(
        doc,
        "순서  ① 프로젝트 개요  ② 데이터 분석 및 전처리 과정  ③ 모델학습 및 최적화 과정  ④ 결과 시각화 및 평가  ⑤ 데이터 프로파일링 리포트  ⑥ 결론 및 향후 계획",
    )


def add_project_sections(doc):
    doc.add_heading("1. 프로젝트 개요", 1)
    doc.add_heading("1.1 추진배경 및 목적", 2)
    for text in [
        "화학 공정 및 플랜트 설비에서는 센서값의 작은 이상 변화가 품질 저하, 설비 고장, 공정 중단으로 이어질 수 있다.",
        "Tennessee Eastman Process 데이터셋은 정상 상태와 다양한 고장 상태를 포함하고 있어 공정 이상탐지 모델의 실험 데이터로 적합하다.",
        "본 과제는 정상 상태 데이터만을 이용해 센서값 예측 모델을 학습하고, 실제값과 예측값의 차이를 anomaly score로 사용해 이상 상태를 탐지하는 것을 목표로 한다.",
        "최종적으로 RandomForestRegressor와 XGBoostRegressor 기반 모델을 비교하고, EDA 결과를 반영한 feature 최적화를 통해 이상탐지 성능을 개선한다.",
    ]:
        add_bullet(doc, text)

    doc.add_heading("1.2 과제 범위", 2)
    table = add_table(doc, 6, 2, [1.7, 4.8])
    set_cell(table.cell(0, 0), "과제구분", True, WD_ALIGN_PARAGRAPH.CENTER)
    set_cell(table.cell(0, 1), "내용", True, WD_ALIGN_PARAGRAPH.CENTER)
    rows = [
        ("데이터 수집", "Kaggle Tennessee Eastman Process CSV 데이터셋 활용"),
        ("데이터 전처리", "정상/고장 데이터 분리, 모델 입력 제외 컬럼 제거, 센서 및 조작변수 구성"),
        ("EDA 분석", "결측치, 중복, 변수 분포, 센서 간 상관관계, 정상/고장 패턴 분석"),
        ("모델 학습", "RandomForestRegressor, XGBoostRegressor 기반 센서 예측 모델 학습"),
        ("이상탐지 평가", "예측 오차 기반 threshold 설정 및 Accuracy, Precision, Recall, F1-score, ROC-AUC 평가"),
    ]
    for r, (a, b) in enumerate(rows, 1):
        set_cell(table.cell(r, 0), a, True, WD_ALIGN_PARAGRAPH.CENTER)
        set_cell(table.cell(r, 1), b)

    doc.add_heading("1.3 과제 추진 방법", 2)
    add_text(doc, "1) 구축 대상 선정 기준", 10, True)
    for text in [
        "TEP 데이터는 정상 상태와 고장 상태가 구분되어 있어 센서 기반 이상탐지 모델 구축에 적합하다.",
        "공정 내 여러 센서값과 조작변수 간의 관계를 학습하여 정상 상태의 센서 패턴을 모델링한다.",
        "정상 상태에서 학습한 센서 예측 모델을 이용해 실제값과 예측값의 차이를 anomaly score로 정의한다.",
        "고장 발생 이후 예측 오차가 증가하는지를 확인하여 공정 이상 상태를 탐지한다.",
    ]:
        add_bullet(doc, text)

    add_text(doc, "2) AI 예측 분석모델 적용 대상", 10, True)
    table = add_table(doc, 2, 4, [1.0, 2.1, 2.1, 1.5])
    for i, text in enumerate(["구분", "수집 데이터", "예측모델인자(독립변수)", "AI예측 분석 대상"]):
        set_cell(table.cell(0, i), text, True, WD_ALIGN_PARAGRAPH.CENTER)
    set_cell(table.cell(1, 0), "TEP 센서 이상 탐지", True, WD_ALIGN_PARAGRAPH.CENTER)
    set_cell(table.cell(1, 1), "정상 학습 데이터\nTEP_FaultFree_Training.csv\n\n정상 테스트 데이터\nTEP_FaultFree_Testing.csv\n\n고장 테스트 데이터\nTEP_Faulty_Testing.csv")
    set_cell(table.cell(1, 2), "센서 변수: xmeas_*\n조작 변수: xmv_*\n예측 대상 센서를 제외한 나머지 변수 사용")
    set_cell(table.cell(1, 3), "정상 상태 센서값 예측 및 예측 오차 기반 공정 이상 탐지")

    add_text(doc, "3) AI 분석모델 구축 프로세스", 10, True)
    table = add_table(doc, 6, 3, [1.5, 2.5, 2.5])
    for i, text in enumerate(["DATA IMPORTING", "AUTO PREDICTION", "USER INSIGHT"]):
        set_cell(table.cell(0, i), text, True, WD_ALIGN_PARAGRAPH.CENTER)
    rows = [
        ("TEP CSV 데이터 수집\n정상/고장 데이터 분리", "EDA 및 데이터 전처리\n센서별 회귀 모델 학습", "성능지표 비교 및 최종 모델 선정"),
        ("Kaggle 데이터셋 및 프로파일링 리포트 활용", "RandomForest / XGBoost 모델 비교", "F1-score, Recall, ROC-AUC 기준 평가"),
        ("결측치, 중복, 컬럼 구조 확인", "정상 test 예측 오차로 threshold 설정", "신규 데이터 이상탐지 로직 구현"),
        ("faultNumber, sample 기준 실제 라벨 생성", "faulty test 데이터 anomaly score 계산", "모델 파일 및 threshold 결과 저장"),
        ("데이터셋/코드/리포트 산출물 정리", "예측값, 실제값, 예측오차 산출", "실무 적용 방안 및 한계점 도출"),
    ]
    for r, row in enumerate(rows, 1):
        for c, text in enumerate(row):
            set_cell(table.cell(r, c), text)


def add_data_sections(doc):
    doc.add_heading("2. 데이터 수집 및 구성", 1)
    doc.add_heading("2.1 데이터 출처", 2)
    add_bullet(doc, "데이터셋: Kaggle Tennessee Eastman Process CSV")
    add_bullet(doc, "출처: https://www.kaggle.com/datasets/afrniomelo/tep-csv")
    doc.add_heading("2.2 데이터셋 개요", 2)
    table = add_table(doc, 5, 3, [2.4, 1.4, 2.7])
    for i, text in enumerate(["파일명", "faultNumber", "사용 목적"]):
        set_cell(table.cell(0, i), text, True, WD_ALIGN_PARAGRAPH.CENTER)
    rows = [
        ("TEP_FaultFree_Training.csv", "0", "정상 상태 모델 학습"),
        ("TEP_FaultFree_Testing.csv", "0", "정상 예측 오차 분포 확인 및 threshold 설정"),
        ("TEP_Faulty_Training.csv", "1~20", "고장 패턴 EDA 참고"),
        ("TEP_Faulty_Testing.csv", "1~20", "최종 이상탐지 평가"),
    ]
    for r, row in enumerate(rows, 1):
        for c, text in enumerate(row):
            set_cell(table.cell(r, c), text)
    add_text(doc, "주요 컬럼은 faultNumber, simulationRun, sample, xmeas_1~xmeas_41, xmv_1~xmv_11로 구성된다. 모델 입력에서는 faultNumber, simulationRun, sample을 제외하고 센서 및 조작변수만 사용하였다.")

    doc.add_heading("3. 데이터 분석 및 전처리", 1)
    doc.add_heading("3.1 탐색적 데이터 분석 결과", 2)
    for text in [
        "YData Profiling 기반 EDA 리포트를 생성하여 컬럼 수, 결측치, 중복, 변수 분포, 상관관계를 확인하였다.",
        "정상 학습 데이터 기준 결측치와 중복 행은 발견되지 않았다.",
        "xmeas_18은 xmeas_19, xmv_9와 높은 상관관계를 보였으며, 이후 EDA 기반 feature 축소 모델의 근거로 사용하였다.",
        "일부 센서는 정상 예측 R2가 매우 높았으나 이상탐지 ROC-AUC가 낮게 나타나, 정상 예측 성능과 이상탐지 성능이 반드시 일치하지 않음을 확인하였다.",
    ]:
        add_bullet(doc, text)
    doc.add_heading("3.2 전처리 방식", 2)
    for text in [
        "정상 학습 데이터는 모델 학습에 사용하고, 정상 테스트 데이터는 threshold 설정에 사용하였다.",
        "고장 테스트 데이터에서는 sample > 160이고 faultNumber > 0인 구간을 이상 구간으로 정의하였다.",
        "센서별 예측 모델은 특정 센서를 y로 두고, 해당 센서를 제외한 나머지 변수를 X로 구성하였다.",
    ]:
        add_bullet(doc, text)


def add_model_sections(doc):
    doc.add_heading("4. 데이터 학습 및 모델 정의", 1)
    doc.add_heading("4.1 이상탐지 접근 방식", 2)
    add_text(doc, "본 과제는 정상 상태 예측 오차 기반의 이상탐지 방식을 사용하였다. 정상 데이터로 센서 예측 모델을 학습한 뒤, 실제 센서값과 예측 센서값의 차이를 anomaly score로 사용하였다.")
    add_text(doc, "anomaly score = abs(actual value - predicted value)")

    doc.add_heading("4.2 RandomForestRegressor 모델 학습", 2)
    add_text(doc, "RandomForestRegressor는 전체 xmeas 센서를 대상으로 센서별 예측 모델을 학습하였다. 정상 예측 성능과 faulty testing 이상탐지 성능을 분리하여 평가하였다.")
    table = add_table(doc, 3, 6, [1.35, 1.1, 1.1, 1.1, 1.1, 1.4])
    for i, text in enumerate(["구분", "R2", "Precision", "Recall", "F1-score", "ROC-AUC"]):
        set_cell(table.cell(0, i), text, True, WD_ALIGN_PARAGRAPH.CENTER)
    rows = [
        ("RF top5 후보 최고", "0.998777", "0.983700", "0.470734", "0.636758", "0.773749"),
        ("RF 전체 센서 최고", "0.969910", "0.977410", "0.501905", "0.663235", "0.763449"),
    ]
    for r, row in enumerate(rows, 1):
        for c, text in enumerate(row):
            set_cell(table.cell(r, c), text, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_text(doc, "RandomForest 전체 센서 평가에서는 xmeas_18이 F1-score 기준 가장 우수하였다. 단, 정상 예측 R2가 가장 높은 센서가 이상탐지 성능까지 가장 좋은 것은 아니었다.")

    doc.add_heading("4.3 XGBoostRegressor 모델 학습", 2)
    add_text(doc, "XGBoostRegressor는 RandomForest와 동일한 센서별 회귀 예측 구조로 학습하였다. RandomizedSearchCV를 이용해 주요 하이퍼파라미터를 탐색한 뒤, 선택된 설정을 적용하였다.")
    table = add_table(doc, 2, 2, [2.0, 4.5])
    set_cell(table.cell(0, 0), "파라미터", True, WD_ALIGN_PARAGRAPH.CENTER)
    set_cell(table.cell(0, 1), "선택값", True, WD_ALIGN_PARAGRAPH.CENTER)
    set_cell(table.cell(1, 0), "XGBoost 설정")
    set_cell(table.cell(1, 1), "n_estimators=700, max_depth=5, learning_rate=0.05, subsample=0.9, colsample_bytree=0.9, min_child_weight=7, gamma=0, reg_alpha=0.01, reg_lambda=5")
    table = add_table(doc, 2, 6, [1.35, 1.1, 1.1, 1.1, 1.1, 1.4])
    for i, text in enumerate(["구분", "R2", "Precision", "Recall", "F1-score", "ROC-AUC"]):
        set_cell(table.cell(0, i), text, True, WD_ALIGN_PARAGRAPH.CENTER)
    for c, text in enumerate(("XGB 전체 센서 최고", "0.983038", "0.976830", "0.558601", "0.710756", "0.784458")):
        set_cell(table.cell(1, c), text, align=WD_ALIGN_PARAGRAPH.CENTER)

    doc.add_heading("4.4 RandomForest와 XGBoost 성능 비교", 2)
    table = add_table(doc, 3, 7, [1.25, 1.0, 1.0, 1.0, 1.0, 1.1, 1.15])
    for i, text in enumerate(["모델", "Sensor", "Threshold", "Precision", "Recall", "F1-score", "ROC-AUC"]):
        set_cell(table.cell(0, i), text, True, WD_ALIGN_PARAGRAPH.CENTER)
    rows = [
        ("RandomForest", "xmeas_18", "0.129288", "0.977410", "0.501905", "0.663235", "0.763449"),
        ("XGBoost", "xmeas_18", "0.096325", "0.976830", "0.558601", "0.710756", "0.784458"),
    ]
    for r, row in enumerate(rows, 1):
        for c, text in enumerate(row):
            set_cell(table.cell(r, c), text, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_text(doc, "기본 전체 feature 비교에서는 XGBoost가 RandomForest보다 F1-score, Recall, ROC-AUC에서 더 높은 성능을 보였다.")

    doc.add_heading("4.5 EDA 기반 Feature 축소 모델", 2)
    add_text(doc, "모델별 기본 성능 비교 후, EDA에서 확인한 센서 간 상관관계를 활용하여 추가 최적화를 수행하였다. xmeas_18은 xmeas_19, xmv_9와 높은 상관관계를 보였으므로, 전체 변수를 사용하는 대신 두 변수만 입력으로 사용하는 축소 feature 모델을 학습하였다.")
    table = add_table(doc, 3, 8, [1.1, 1.6, 0.85, 0.85, 0.85, 0.85, 0.85, 1.0])
    for i, text in enumerate(["모델", "입력 변수", "Accuracy", "Precision", "Recall", "F1-score", "ROC-AUC", "비고"]):
        set_cell(table.cell(0, i), text, True, WD_ALIGN_PARAGRAPH.CENTER)
    rows = [
        ("전체 Feature RF", "xmeas_18 제외 전체 변수", "0.575254", "0.977410", "0.501905", "0.663235", "0.763449", "비교 기준"),
        ("EDA 축소 RF", "xmeas_19, xmv_9", "0.787302", "0.855389", "0.896288", "0.875361", "0.759377", "최종 RF 모델"),
    ]
    for r, row in enumerate(rows, 1):
        for c, text in enumerate(row):
            set_cell(table.cell(r, c), text, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_text(doc, "EDA 기반 축소 Feature 모델은 Precision은 감소했지만 Recall과 F1-score가 크게 개선되어, 이상탐지 목적상 가장 실용적인 RandomForest 최종 모델로 판단하였다.")


def add_result_sections(doc):
    doc.add_heading("5. 최종 결과 시각화 및 평가", 1)
    doc.add_heading("5.1 평가 지표", 2)
    for text in [
        "회귀 예측 성능은 R2, MAE, RMSE로 평가하였다.",
        "이상탐지 성능은 Accuracy, Precision, Recall, F1-score, ROC-AUC, Confusion Matrix로 평가하였다.",
        "최종 모델 선정은 R2가 아닌 F1-score, Recall, ROC-AUC를 중심으로 수행하였다.",
    ]:
        add_bullet(doc, text)
    doc.add_heading("5.2 최종 RandomForest 결과", 2)
    table = add_table(doc, 10, 2, [2.0, 4.5])
    set_cell(table.cell(0, 0), "항목", True, WD_ALIGN_PARAGRAPH.CENTER)
    set_cell(table.cell(0, 1), "값", True, WD_ALIGN_PARAGRAPH.CENTER)
    rows = [
        ("Target Sensor", "xmeas_18"),
        ("Input Features", "xmeas_19, xmv_9"),
        ("Threshold 기준", "정상 test 예측 오차의 91 percentile"),
        ("Threshold", "0.027403"),
        ("Accuracy", "0.787302"),
        ("Precision", "0.855389"),
        ("Recall", "0.896288"),
        ("F1-score", "0.875361"),
        ("ROC-AUC", "0.759377"),
    ]
    for r, (a, b) in enumerate(rows, 1):
        set_cell(table.cell(r, 0), a, True, WD_ALIGN_PARAGRAPH.CENTER)
        set_cell(table.cell(r, 1), b)
    add_text(doc, "Confusion Matrix: [[38780, 121220], [82970, 717030]]")
    add_text(doc, "최종 모델은 실제 이상 구간의 약 89.6%를 탐지하였다. 정상 구간 일부를 이상으로 판단하는 오탐은 증가했지만, 이상탐지 목적상 Recall과 F1-score가 크게 개선되어 최종 모델로 적합하다고 판단하였다.")

    doc.add_heading("6. 데이터 프로파일링 리포트", 1)
    for text in [
        "TEP_FaultFree_Training.csv.html, TEP_FaultFree_Testing.csv.html, TEP_Faulty_Training.csv.html, TEP_Faulty_Testing.csv.html 파일을 생성하였다.",
        "프로파일링 리포트에서는 변수 타입, 결측치, 중복, 분포, 상관관계, 주요 경고 항목을 확인하였다.",
        "EDA 결과 중 xmeas_18과 xmeas_19, xmv_9의 높은 상관관계는 최종 feature 축소 모델 구성의 주요 근거가 되었다.",
    ]:
        add_bullet(doc, text)

    doc.add_heading("7. 결론 및 향후 계획", 1)
    doc.add_heading("7.1 모델 개발 결과 요약", 2)
    add_text(doc, "본 과제에서는 TEP 정상 데이터를 이용하여 센서 예측 모델을 학습하고, 예측 오차 기반 이상탐지 모델을 구현하였다. 기본 모델 비교에서는 XGBoost가 높은 F1-score를 보였고, RandomForest는 EDA 기반 feature 축소를 통해 Recall과 F1-score를 크게 개선하였다.")
    doc.add_heading("7.2 실무 적용 방안", 2)
    for text in [
        "신규 공정 데이터가 입력되면 xmeas_19, xmv_9를 이용해 xmeas_18을 예측하고, 실제값과의 차이를 anomaly score로 계산한다.",
        "anomaly score가 정상 데이터 기반 threshold를 초과하면 해당 시점을 이상 상태로 판단한다.",
        "모델 파일과 threshold 정보를 함께 저장하여 재학습 없이 이상탐지 로직을 재사용할 수 있다.",
    ]:
        add_bullet(doc, text)
    doc.add_heading("7.3 한계점 및 개선 방향", 2)
    for text in [
        "RandomForest와 XGBoost는 row 단위 표 형태 모델이므로 TEP 데이터의 시간적 의존성을 직접 학습하지 못한다.",
        "향후 LSTM, GRU, 1D-CNN, Autoencoder 등 시계열 딥러닝 기반 모델로 확장할 수 있다.",
        "고장 유형별 성능을 별도로 분석하여 특정 fault에 강한 센서 조합과 모델을 추가로 탐색할 필요가 있다.",
        "여러 센서의 normalized error를 결합한 ensemble anomaly score를 적용하면 Recall과 안정성을 개선할 수 있다.",
    ]:
        add_bullet(doc, text)


def add_charts(doc):
    p = doc.add_paragraph()
    p.paragraph_format.page_break_before = True
    run = p.add_run("부록. 결과 그래프")
    style_run(run, 16, True)

    charts = [
        ("그림 1. RF와 XGBoost의 이상탐지 F1-score 비교", r"report\charts\rf_xgb_anomaly_top_f1.png", "XGBoost는 전체 센서 이상탐지 기준에서 xmeas_18 91 percentile 조합의 F1-score가 0.710756으로 RandomForest 전체 feature 모델보다 높게 나타났다."),
        ("그림 2. EDA 기반 Feature 축소 전후 성능 비교", r"report\charts\eda_feature_comparison.png", "EDA 기반 축소 모델은 Precision은 낮아졌지만 Recall과 F1-score가 크게 개선되어 이상탐지 목적에 더 적합한 결과를 보였다."),
        ("그림 3. RandomForest와 XGBoost의 top5 xmeas R2 비교", r"report\charts\top5_xmeas_r2_rf_xgb.png", "정상 예측 R2는 두 모델 모두 높게 나타났으나, R2 순위가 이상탐지 성능을 직접 보장하지는 않았다."),
        ("그림 4. 최종 EDA 축소 Feature 모델 Confusion Matrix", r"report\charts\eda_confusion_matrix.png", "최종 모델은 실제 이상 800,000건 중 717,030건을 탐지하여 Recall 0.896288을 기록하였다."),
    ]
    for title, img, desc in charts:
        add_text(doc, title, 11, True)
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(img, width=Inches(6.2))
        add_text(doc, desc, 9)


def main():
    doc = setup_doc()
    add_cover(doc)
    add_intro(doc)
    add_project_sections(doc)
    add_data_sections(doc)
    add_model_sections(doc)
    add_result_sections(doc)
    add_charts(doc)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
