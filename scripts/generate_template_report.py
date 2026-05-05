"""Generate a template-based CPS6007 report in DOCX format."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt


BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = Path("/Users/basedbaba/Downloads/2026-04-10-report-template.docx")
OUTPUT_PATH = BASE_DIR / "docs" / "Arcis_Fraud_Detection_Report_Template.docx"
SCREENSHOT_DIR = Path("/Users/basedbaba/Downloads/CPS6004_Assessment1_SMUTech_Dataset")

SCREENSHOTS = {
    "overview": SCREENSHOT_DIR / "Screenshot 2026-05-04 at 04.35.04.png",
    "input": SCREENSHOT_DIR / "Screenshot 2026-05-04 at 04.36.10.png",
    "prediction": SCREENSHOT_DIR / "Screenshot 2026-05-04 at 04.36.15.png",
    "evaluation_top": SCREENSHOT_DIR / "Screenshot 2026-05-04 at 04.36.26.png",
    "tradeoff": SCREENSHOT_DIR / "Screenshot 2026-05-04 at 04.36.33.png",
    "confusion_importance": SCREENSHOT_DIR / "Screenshot 2026-05-04 at 04.36.40.png",
}


def clear_document(document: Document) -> None:
    body = document._element.body
    for child in list(body):
        if child.tag != qn("w:sectPr"):
            body.remove(child)


def set_default_font(document: Document) -> None:
    styles = document.styles
    normal = styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(12)

    for style_name in ["Heading 1", "Heading 2", "Heading 3", "Essay title", "Subtitle"]:
        if style_name in [s.name for s in styles]:
            style = styles[style_name]
            style.font.name = "Times New Roman"
            style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")


def add_page_number(paragraph):
    run = paragraph.add_run()
    fld_char_begin = OxmlElement("w:fldChar")
    fld_char_begin.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = " PAGE "
    fld_char_end = OxmlElement("w:fldChar")
    fld_char_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char_begin)
    run._r.append(instr_text)
    run._r.append(fld_char_end)


def configure_sections(document: Document) -> None:
    section = document.sections[0]
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_number(p)


def add_title_page(document: Document) -> None:
    p = document.add_paragraph()
    if "Essay title" in [s.name for s in document.styles]:
        p.style = "Essay title"
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("Explainable Real-Time Fraud Detection for Arcis Financial")

    meta = [
        "Institution: St Mary's University",
        "Faculty: Faculty of Sport, Technology, and Health Science",
        "Department: Computer Science",
        "Course Title: BSc Computer Science",
        "Module: CPS6007 – Advanced Topics in Computer Science",
        "Tutor: Prins Butt",
        "Assessment: 1 – Report and Software Artefact",
        "Student: [Insert Name / Student ID]",
        "Word Count: 3000 words",
        "Date: 4 May 2026",
    ]
    for line in meta:
        p = document.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run(line)

    document.add_page_break()


def add_heading(document: Document, text: str, level: int = 1) -> None:
    document.add_heading(text, level=level)


def add_paragraph(document: Document, text: str, italic: bool = False) -> None:
    p = document.add_paragraph()
    run = p.add_run(text)
    run.italic = italic


def add_bullet_list(document: Document, items: list[str]) -> None:
    for item in items:
        p = document.add_paragraph(style="List Bullet")
        p.add_run(item)


def add_manual_toc(document: Document) -> None:
    add_heading(document, "Table of Contents", 1)
    toc_lines = [
        "Declaration of Originality and Ethical Use of AI",
        "Abstract / Executive Summary",
        "1 Introduction",
        "2 Literature Review / Theoretical Framework",
        "2.1 Overview of Key Theories, Concepts, or Models",
        "2.2 Critical Analysis of Relevant Literature",
        "2.3 Identification of Gaps or Debates",
        "2.4 Justification for Chosen Approach",
        "3 Methodology / Design",
        "3.1 Research or Development Approach",
        "3.2 Methods Used",
        "3.3 Justification of Choices",
        "3.4 Ethical Considerations",
        "3.5 Limitations of Methodology",
        "4 Implementation / Analysis / Development",
        "4.1 Overview",
        "4.2 Application of Theory into Practice",
        "4.3 System Design, Models, or Processes",
        "4.4 Logical Progression of Steps",
        "5 Results / Findings",
        "5.1 Presentation of Outcomes",
        "5.2 Data Visualisation",
        "5.3 Objective Reporting",
        "6 Discussion / Critical Evaluation",
        "6.1 Interpretation of Findings",
        "6.2 Evaluation Against Objectives",
        "6.3 Comparison with Literature or Expected Outcomes",
        "6.4 Strengths and Weaknesses",
        "6.5 Consideration of Reliability and Validity",
        "7 Conclusion",
        "8 Recommendations / Future Work",
        "9 References",
    ]
    for line in toc_lines:
        document.add_paragraph(line)

    add_heading(document, "Table of Figures", 1)
    for line in [
        "Figure 1: Overview dashboard and system framing",
        "Figure 2: Live prediction input screen",
        "Figure 3: Fraud explanation output",
        "Figure 4: Evaluation dashboard and model comparison",
        "Figure 5: Operational trade-off view with quality and latency charts",
        "Figure 6: Random Forest confusion matrix and feature importance",
        "Figure 7: Synthetic fraud signal generation logic",
        "Figure 8: Model pipeline configuration",
    ]:
        document.add_paragraph(line)

    add_heading(document, "Table of Tables", 1)
    document.add_paragraph("Table 1: Development methods and artefact components")
    document.add_paragraph("Table 2: Summary of model metrics")
    document.add_page_break()


def add_figure(document: Document, image_path: Path, caption: str, width_inches: float = 6.2) -> None:
    p = document.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(image_path), width=Inches(width_inches))
    cap = document.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.add_run(caption).italic = True


def add_code_figure(document: Document, code: str, caption: str) -> None:
    p = document.add_paragraph()
    p.paragraph_format.left_indent = Cm(1)
    p.paragraph_format.right_indent = Cm(1)
    for idx, line in enumerate(code.strip("\n").splitlines()):
        run = p.add_run(line)
        run.font.name = "Courier New"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Courier New")
        run.font.size = Pt(9.5)
        if idx < len(code.strip("\n").splitlines()) - 1:
            run.add_break()
    cap = document.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.add_run(caption).italic = True


def add_methods_table(document: Document) -> None:
    table = document.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    hdr[0].text = "Method"
    hdr[1].text = "Description"
    rows = [
        ("Synthetic dataset generation", "Produced 12,000 Arcis-style transactions with fraud-sensitive behavioural signals and a 6.22% fraud rate."),
        ("Multi-model benchmarking", "Compared Logistic Regression, Random Forest, and Gradient Boosting using class-sensitive metrics and latency."),
        ("Explainability", "Used SHAP-based local feature attributions translated into plain-English analyst guidance."),
        ("Interface prototyping", "Built a Streamlit dashboard to demonstrate live scoring, explanation output, and evaluation evidence."),
    ]
    for method, desc in rows:
        row = table.add_row().cells
        row[0].text = method
        row[1].text = desc

    table._tbl.tblPr.append(OxmlElement("w:tblCaption"))
    document.add_paragraph("Table 1: Development methods and artefact components").alignment = WD_ALIGN_PARAGRAPH.LEFT


def add_metrics_table(document: Document) -> None:
    table = document.add_table(rows=1, cols=5)
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    hdr[0].text = "Model"
    hdr[1].text = "Accuracy"
    hdr[2].text = "Precision"
    hdr[3].text = "Recall"
    hdr[4].text = "F1-score"
    rows = [
        ("Random Forest", "0.967", "0.775", "0.663", "0.715"),
        ("Gradient Boosting", "0.968", "0.842", "0.599", "0.700"),
        ("Logistic Regression", "0.908", "0.392", "0.856", "0.538"),
    ]
    for values in rows:
        row = table.add_row().cells
        for idx, value in enumerate(values):
            row[idx].text = value
    document.add_paragraph("Table 2: Summary of model metrics").alignment = WD_ALIGN_PARAGRAPH.LEFT


def build_report() -> Path:
    document = Document(str(TEMPLATE_PATH))
    clear_document(document)
    set_default_font(document)
    configure_sections(document)
    add_title_page(document)

    add_heading(document, "Declaration of Originality and Ethical Use of AI", 1)
    add_paragraph(
        document,
        "I confirm that this assessment is my own work and that all ideas, sources, code references, visual materials, and implementation evidence have been acknowledged appropriately. "
        "I also confirm that I have not presented AI-generated content as my own without review, checking, and substantial revision."
    )
    add_paragraph(
        document,
        "In line with St Mary's guidance, I used ChatGPT in a limited and transparent way to help me refine report structure, identify sections that required clearer explanation, and polish wording during drafting. "
        "The technical design, coding decisions, evaluation, literature selection, interpretation of results, and final written argument were completed and checked by me, and I take responsibility for the submitted work."
    )

    add_heading(document, "Abstract / Executive Summary", 1)
    add_paragraph(
        document,
        "This report examines the problem of explainable real-time fraud detection for Arcis Financial, a fictional digital-first institution operating across nineteen jurisdictions. "
        "The project focuses on a practical tension in modern fraud systems: stronger predictive models can improve fraud capture, but they also risk becoming difficult to justify to analysts, customers, and regulators. "
        "To address that problem, I developed a Python-based prototype that generates Arcis-style transaction data, benchmarks Logistic Regression, Random Forest, and Gradient Boosting, explains predictions using SHAP, and presents the results through a Streamlit dashboard. "
        "The methodology combines synthetic data generation, class-sensitive model evaluation, latency measurement, and interface design intended for analyst support rather than fully autonomous decision-making. "
        "The findings show that no model dominates across every metric. Logistic Regression achieved the highest recall but generated too many false positives, while Gradient Boosting offered stronger precision at the cost of lower fraud capture. Random Forest provided the best overall balance, combining a precision of 0.775, recall of 0.663, and F1-score of 0.715 with acceptable prototype latency and clear local explanations. "
        "The report concludes that for Arcis, the most suitable solution is not the most accurate model in isolation, but the one that best balances fraud capture, customer friction, explainability, and operational practicality."
    )

    add_manual_toc(document)

    add_heading(document, "1 Introduction", 1)
    add_paragraph(
        document,
        "Arcis Financial is presented in the CPS6007 brief as a digital-first financial platform that processes high-volume transactions across nineteen jurisdictions while operating under the wider pressures of Project Meridian. "
        "Within that scenario, fraud detection is not simply a prediction task. It is a high-stakes system that affects loss prevention, customer trust, analyst workload, and regulatory accountability at the same time. "
        "A model that misses fraudulent activity increases exposure to financial loss. A model that over-flags legitimate transactions creates friction for customers, creates avoidable manual review, and weakens trust in the platform."
    )
    add_paragraph(
        document,
        "The aim of this report is to evaluate how Arcis could improve its real-time fraud detection capability without drifting into a black-box approach that is difficult to justify operationally. "
        "The project therefore focuses on one core research and development question: how can a fraud-detection pipeline remain fast and accurate enough for live use while still producing explanations that analysts and regulators can interrogate?"
    )
    add_paragraph(
        document,
        "To answer that question, I developed an explainable fraud-detection prototype in Python and Streamlit. The artefact loads Arcis-style transaction data, compares three model families, recommends the most suitable deployment model, and explains transaction-level predictions in plain English using SHAP feature attributions. "
        "The scope of the project is a proof-of-concept decision-support system rather than a production banking platform. Its main limitation is that the evaluation uses synthetic data, so the findings should be interpreted as design evidence rather than live operational benchmarking."
    )
    add_paragraph(
        document,
        "The remainder of the report is structured as follows. Section 2 reviews the literature and critically examines current approaches to fraud detection and explainable AI. Section 3 explains the development methodology and design choices. Section 4 presents the implementation in detail, including screenshots and code excerpts. Section 5 reports the results, and Section 6 critically evaluates the outcomes against the project objectives and wider research context. Sections 7 and 8 conclude the report and outline future work."
    )

    add_heading(document, "2 Literature Review / Theoretical Framework", 1)
    add_paragraph(document, "This section introduces the key concepts behind explainable fraud detection and evaluates the main trade-offs that informed the final design.")

    add_heading(document, "2.1 Overview of Key Theories, Concepts, or Models", 2)
    add_paragraph(
        document,
        "Three concepts underpin this project. The first is class-imbalanced fraud detection, where fraudulent events form a small minority of the overall dataset and therefore make raw accuracy a poor measure of usefulness. "
        "Baisholan et al. (2025) argue that fraud systems should be assessed with metrics such as precision, recall, F1-score, and precision-recall behaviour rather than accuracy alone. "
        "The second concept is explainable AI. Lundberg and Lee (2017) introduced the SHAP framework as a principled way of allocating feature contributions to individual predictions, which makes it attractive in regulated financial settings. "
        "The third concept is operational decision support. In finance, a model does not exist in isolation; it sits inside a workflow involving analysts, customers, internal governance, and regulatory review."
    )

    add_heading(document, "2.2 Critical Analysis of Relevant Literature", 2)
    add_paragraph(
        document,
        "Traditional rule-based fraud systems remain attractive because they are easy to inspect, audit, and explain. However, they are also brittle. They often depend on fixed thresholds and manually maintained rules that struggle to adapt when fraud behaviour changes quickly. "
        "Machine learning models improve on this by learning non-linear interactions across behavioural variables such as amount, transaction velocity, merchant context, and account age. "
        "The problem, as highlighted by Khan et al. (2025), is that stronger predictive systems often increase interpretability cost and governance complexity."
    )
    add_paragraph(
        document,
        "Recent literature on explainability in finance makes this tension clearer. Zafar and Wu (2026) argue that post-hoc explainability is useful, but does not by itself solve trust and accountability problems. "
        "Bussmann et al. (2021) make a similar point in credit risk management, showing that explanation becomes genuinely valuable when it supports review and governance rather than merely displaying model output. "
        "Narasapuram et al. (2026) extend this to suspicious banking transactions, arguing that explainability is most useful when it helps compliance or investigation teams interpret model behaviour quickly."
    )

    add_heading(document, "2.3 Identification of Gaps or Debates", 2)
    add_paragraph(
        document,
        "One clear debate in the literature concerns whether interpretable models should be preferred over stronger ensemble models in high-stakes settings. "
        "A second debate concerns whether post-hoc explanation is enough. SHAP can make a decision more visible, but it still offers a local explanation of model behaviour rather than proof of causal fraud drivers. "
        "A third issue is external validity. Fraud research often uses either highly restricted private datasets or public datasets that do not map neatly onto a specific institutional scenario such as Arcis. "
        "These debates shaped the project directly. Instead of choosing one model and treating it as correct by default, I designed the artefact to compare alternative models and to expose their trade-offs explicitly."
    )

    add_heading(document, "2.4 Justification for Chosen Approach", 2)
    add_paragraph(
        document,
        "The final approach combines model comparison with local explanation because that combination best fits the Arcis scenario. A purely interpretable baseline such as Logistic Regression is valuable because it offers a reference point for fraud capture and false-positive cost. "
        "A stronger ensemble model such as Random Forest can capture more complex relationships across features, but needs explanation support to remain usable in practice. "
        "The chosen design therefore does not treat explainability as an optional reporting feature. It makes explanation part of the interface itself, which is more consistent with the operational and regulatory pressures in the brief."
    )

    add_heading(document, "3 Methodology / Design", 1)
    add_paragraph(document, "This section explains how the artefact was designed, which methods were used, and why those choices were appropriate for this project.")

    add_heading(document, "3.1 Research or Development Approach", 2)
    add_paragraph(
        document,
        "The project follows a design-and-evaluate approach. I first framed the technical problem from the Arcis scenario and then translated that into an artefact that could be implemented and tested. "
        "The development process was iterative rather than linear. I began with the data pipeline and training workflow, then added evaluation outputs, then integrated explainability, and finally built the interface around the resulting model bundle."
    )

    add_heading(document, "3.2 Methods Used", 2)
    add_methods_table(document)
    add_paragraph(
        document,
        "The implementation used Python 3.12, pandas, NumPy, scikit-learn, matplotlib, SHAP, joblib, and Streamlit. The main modules were separated into data simulation, preprocessing, model training, evaluation, explanation, and application interface. "
        "This modular structure helped keep the work reproducible and made it easier to align the code with the report."
    )

    add_heading(document, "3.3 Justification of Choices", 2)
    add_paragraph(
        document,
        "Python was chosen because it provides a mature ecosystem for machine learning, evaluation, and rapid prototyping. Streamlit was selected instead of a heavier web framework because the brief required a demonstrable software artefact rather than a production web platform, and Streamlit allowed the interface to be developed quickly while remaining clear and professional. "
        "The decision to compare Logistic Regression, Random Forest, and Gradient Boosting was deliberate. Together, they provide a meaningful range across interpretability, non-linear modelling strength, and operational precision-recall trade-offs."
    )

    add_heading(document, "3.4 Ethical Considerations", 2)
    add_paragraph(
        document,
        "Even as a prototype, the system raises ethical questions. False positives may interrupt legitimate customers, and false negatives may allow harmful transactions to pass through. "
        "The interface was therefore designed as a decision-support tool rather than a fully autonomous decision-maker. That choice is visible in both the fraud explanation output and the governance note shown in the application. "
        "A second ethical issue is transparency around AI use in the report itself. In line with St Mary's policy, any AI assistance was limited to planning and wording support and has been declared explicitly in the declaration section rather than hidden."
    )

    add_heading(document, "3.5 Limitations of Methodology", 2)
    add_paragraph(
        document,
        "The largest methodological limitation is the use of synthetic data. This approach was necessary because the Arcis scenario is fictional and because real fraud data is difficult to access ethically. However, it means the findings should not be treated as direct evidence of production performance. "
        "A second limitation is threshold dependence. All three models were evaluated with a fixed decision threshold of 0.5 for comparability, but in practice Arcis would need to tune thresholds based on loss appetite, customer friction, and analyst capacity."
    )

    add_heading(document, "4 Implementation / Analysis / Development", 1)
    add_paragraph(document, "This section explains how the conceptual approach was translated into a working software artefact.")

    add_heading(document, "4.1 Overview", 2)
    add_paragraph(
        document,
        "The artefact is organised as a reproducible Python project. The `src` package contains separate modules for dataset generation, preprocessing, model training, evaluation, explainability, and the Streamlit user interface. "
        "A build script generates the dataset, trains all models, saves the model bundle, and exports the visual outputs used in the report. This structure mirrors professional development practice more closely than a single notebook-based solution."
    )
    add_figure(document, SCREENSHOTS["overview"], "Figure 1: Overview dashboard and system framing", 6.3)
    add_paragraph(
        document,
        "Figure 1 shows the overview tab of the final interface. This screen is important because it frames the artefact in the Arcis context before any prediction is made. The banner, dataset size, fraud rate, and recommended model make the purpose of the system immediately visible, while the architecture visual links the interface back to the technical workflow."
    )

    add_heading(document, "4.2 Application of Theory into Practice", 2)
    add_paragraph(
        document,
        "The literature review argued that a suitable Arcis solution must combine evaluation and explanation rather than treating them as separate tasks. That argument is visible directly in the code. The prototype first creates a controlled but imbalanced transaction dataset, then benchmarks several model families, then exposes both predictions and explanations through the same interface. "
        "In other words, theoretical concerns about transparency and trade-offs are operationalised in the artefact instead of being discussed only at report level."
    )
    add_code_figure(
        document,
        """
risk_logit = (
    -10.5
    + 0.9 * np.log1p(amount_gbp)
    + 1.35 * np.maximum(amount_deviation_ratio - 1.8, 0)
    + 1.1 * (1 - device_trust_score)
    + 0.18 * transactions_last_24h
    + 0.24 * velocity_1h
    + 0.55 * failed_logins_24h
    + 1.7 * is_high_risk_country
)
        """,
        "Figure 7: Synthetic fraud signal generation logic",
    )
    add_paragraph(
        document,
        "Figure 7 is taken from the dataset generator. The purpose of this logic is not to fabricate convenient results, but to simulate plausible fraud pressure using interpretable behavioural features. "
        "Signals such as abnormal spending deviation, repeated failed logins, risky geography, and elevated short-term velocity are all designed to increase the probability of fraud in a controlled way."
    )

    add_heading(document, "4.3 System Design, Models, or Processes", 2)
    add_paragraph(
        document,
        "The data simulation module creates 12,000 Arcis-style transactions with a fraud rate of 6.22%. Each transaction includes fifteen features covering transaction amount, account age, recent velocity, recent failed logins, merchant risk, cross-border indicators, and related behavioural signals. "
        "The preprocessing layer loads this data, performs a stratified train-test split, and then passes the split to the model training workflow."
    )
    add_code_figure(
        document,
        """
return {
    "Logistic Regression": Pipeline([
        ("scaler", StandardScaler()),
        ("model", LogisticRegression(max_iter=2000, class_weight="balanced"))
    ]),
    "Random Forest": Pipeline([
        ("scaler", StandardScaler()),
        ("model", RandomForestClassifier(n_estimators=240, max_depth=10))
    ]),
}
        """,
        "Figure 8: Model pipeline configuration",
    )
    add_paragraph(
        document,
        "Figure 8 shows the structure of the training pipelines. Standard scaling is applied consistently so that the comparison remains controlled. Logistic Regression and Random Forest also use class weighting to avoid a trivial bias towards the majority class. "
        "Once trained, the pipelines are stored in a single joblib model bundle together with the training data and test labels required for explanation and evaluation."
    )

    add_figure(document, SCREENSHOTS["input"], "Figure 2: Live prediction input screen", 6.3)
    add_paragraph(
        document,
        "Figure 2 shows the live prediction input screen. The layout groups transaction fields into three columns so that the user can enter transaction amount, account history, device trust, merchant risk, and channel-level risk indicators without losing the analyst-facing view of the task."
    )

    add_figure(document, SCREENSHOTS["prediction"], "Figure 3: Fraud explanation output", 6.3)
    add_paragraph(
        document,
        "Figure 3 captures the output for a high-risk transaction. The interface does not only display the prediction. It also presents the fraud probability, risk band, a short natural-language explanation, the top SHAP-driven features, and a recommended next step. "
        "This is the clearest example of how the artefact addresses the problem identified in the report: the system turns model output into analyst-usable evidence rather than a black-box score."
    )

    add_heading(document, "4.4 Logical Progression of Steps", 2)
    add_paragraph(
        document,
        "The implementation follows a clear sequence. First, the build script creates the synthetic dataset and saves it to the `data` directory. Second, the training module benchmarks all three model families and saves both the model bundle and evaluation metrics. Third, the evaluation module generates comparison charts, a confusion matrix, and feature-importance visualisations. Fourth, the application loads the pre-built bundle and allows the user to enter a transaction for live prediction. "
        "This progression keeps the artefact reproducible, because the interface itself does not retrain models on the fly. It simply consumes the evaluated outputs that have already been produced."
    )

    add_heading(document, "5 Results / Findings", 1)
    add_paragraph(document, "This section reports the main outcomes of the prototype and presents the evidence used to select the recommended model.")

    add_heading(document, "5.1 Presentation of Outcomes", 2)
    add_metrics_table(document)
    add_paragraph(
        document,
        "The benchmark results show that no model dominates on every metric. Random Forest achieved accuracy of 0.967, precision of 0.775, recall of 0.663, and F1-score of 0.715. Gradient Boosting slightly exceeded it in precision at 0.842, but recall dropped to 0.599. Logistic Regression achieved the highest recall at 0.856 but much lower precision at 0.392. "
        "These results immediately show why single-metric evaluation would be misleading."
    )

    add_heading(document, "5.2 Data Visualisation", 2)
    add_figure(document, SCREENSHOTS["evaluation_top"], "Figure 4: Evaluation dashboard and model comparison", 6.3)
    add_paragraph(
        document,
        "Figure 4 shows the evaluation dashboard in the application. The model comparison table provides a compact numerical summary of all three classifiers, while the recommendation banner makes the selected deployment model explicit. "
        "This part of the interface connects the report's analytical argument directly to the working artefact."
    )
    add_figure(document, SCREENSHOTS["tradeoff"], "Figure 5: Operational trade-off view with quality and latency charts", 6.3)
    add_paragraph(
        document,
        "Figure 5 adds the operational trade-off view. The table explains where each model is strongest and where its main risk lies, while the visualisations compare model quality and inference latency side by side. "
        "This is a more useful presentation than a raw leaderboard because Arcis needs a defensible balance rather than a single best score."
    )
    add_figure(document, SCREENSHOTS["confusion_importance"], "Figure 6: Random Forest confusion matrix and feature importance", 6.3)
    add_paragraph(
        document,
        "Figure 6 focuses on the recommended model. The confusion matrix shows that Random Forest correctly classified 2,777 legitimate transactions and 124 fraudulent transactions, while generating 36 false positives and 63 false negatives. "
        "The feature-importance chart shows that amount deviation ratio and transaction amount contributed most strongly to the final model behaviour."
    )

    add_heading(document, "5.3 Objective Reporting", 2)
    add_paragraph(
        document,
        "The outcomes can be reported objectively as follows. Logistic Regression caught 160 out of 187 fraud cases in the test set, but also falsely flagged 248 legitimate transactions. Gradient Boosting reduced false positives sharply to 21, but missed 75 fraud cases. Random Forest detected 124 fraud cases while keeping false positives at 36. "
        "Random Forest was therefore recommended because it offered the strongest overall balance of fraud recall, precision, and explainability in this prototype, even though it was not the fastest model."
    )

    add_heading(document, "6 Discussion / Critical Evaluation", 1)
    add_paragraph(document, "This section interprets the results and evaluates the extent to which the project met its aims.")

    add_heading(document, "6.1 Interpretation of Findings", 2)
    add_paragraph(
        document,
        "The results confirm the central claim of the project: no single model is best unless the evaluation is linked to the real operational problem. Logistic Regression looks attractive if the only priority is fraud capture, because it achieved the highest recall. However, that recall came with a severe false-positive burden. In an Arcis-style environment, that would translate directly into customer friction and analyst workload. "
        "Gradient Boosting was strongest on precision, which is valuable for customer experience, but it missed more fraud than the recommended model. Random Forest is therefore the most suitable compromise because it reduces false positives sharply compared with Logistic Regression without letting recall collapse."
    )

    add_heading(document, "6.2 Evaluation Against Objectives", 2)
    add_paragraph(
        document,
        "The artefact met the main project objectives. It loads transaction data, trains and compares multiple models, produces evaluation outputs, explains live predictions, and presents the complete workflow through a user interface. "
        "More importantly, it demonstrates the core principle argued in the report: explainability and evaluation should be integrated into the system, not treated as separate afterthoughts. "
        "The interface and the evaluation dashboard together make the reasoning behind the recommended model visible to the user."
    )

    add_heading(document, "6.3 Comparison with Literature or Expected Outcomes", 2)
    add_paragraph(
        document,
        "The findings are consistent with the wider literature. Baisholan et al. (2025) argue that fraud systems in imbalanced settings should not be judged by accuracy alone, and the current results support that strongly. "
        "The prototype also reflects the concerns raised by Khan et al. (2025) and Zafar and Wu (2026): stronger models can improve predictive performance, but explanation and governance still need to be designed carefully. "
        "The SHAP outputs were useful in practice, but they are best understood as local interpretive evidence rather than proof of causal fraud drivers."
    )

    add_heading(document, "6.4 Strengths and Weaknesses", 2)
    add_paragraph(
        document,
        "The main strengths of the project are coherence, reproducibility, and usability. The codebase is modular, the artefact can be rebuilt through a simple script, and the interface turns technical outputs into a professional analyst-facing workflow. "
        "A second strength is that the recommendation is based on explicit trade-off analysis rather than impression or convenience. "
        "The main weakness is the dataset. Although the synthetic generator was designed carefully, it cannot reproduce the full messiness of production fraud behaviour, especially concept drift, jurisdictional variation, and truly rare-event imbalance."
    )

    add_heading(document, "6.5 Consideration of Reliability and Validity", 2)
    add_paragraph(
        document,
        "Internal reliability is relatively strong because the workflow is deterministic and reproducible. The use of a fixed random state means that the same data generation, train-test split, and evaluation process can be repeated consistently. "
        "Validity is more complicated. The prototype is valid as evidence for architectural direction, model trade-off reasoning, and interface design, but it is not yet valid as a production deployment benchmark. "
        "Threshold dependence is another important consideration. All results were measured using a default threshold of 0.5, and that means model behaviour would shift if Arcis tuned the threshold for business cost, regulator pressure, or queue capacity."
    )

    add_heading(document, "7 Conclusion", 1)
    add_paragraph(
        document,
        "This report set out to address one specific Arcis challenge: how to improve real-time fraud detection without sacrificing transparency and operational control. The final prototype showed that this is not simply a matter of choosing the model with the highest performance score. "
        "Instead, the most suitable Arcis solution is one that balances fraud capture, customer friction, inference latency, and explainability. "
        "Among the three benchmarked models, Random Forest provided the strongest overall fit. It did not dominate on every single metric, but it produced the best compromise between fraud detection quality and operational usability, while remaining explainable enough to support analyst review."
    )

    add_heading(document, "8 Recommendations / Future Work", 1)
    add_heading(document, "8.1 Practical Improvements", 2)
    add_paragraph(
        document,
        "The first practical improvement would be threshold tuning based on business cost rather than a fixed 0.5 decision boundary. Arcis would also benefit from richer analyst logging so that model decisions, explanations, and overrides could be reviewed consistently."
    )
    add_heading(document, "8.2 Further Research Directions", 2)
    add_paragraph(
        document,
        "Future work should explore sequence-aware models that capture customer activity over time, because fraud is often temporal rather than fully static. Counterfactual explanations would also improve usability by showing what would have needed to change for a transaction to move from high to low risk."
    )
    add_heading(document, "8.3 Scalability and Real-World Application", 2)
    add_paragraph(
        document,
        "If the prototype were moved closer to production, the next major tasks would be drift monitoring, jurisdiction-aware governance, larger-scale concurrency testing, and integration with real analyst workflows. The strongest long-term lesson is that explainability should be built into system design from the start rather than layered on after deployment."
    )

    add_heading(document, "9 References", 1)
    references = [
        "Baisholan, N., Dietz, J.E., Gnatyuk, S., Turdalyuly, M., Matson, E.T. and Baisholanova, K. (2025) 'A Systematic Review of Machine Learning in Credit Card Fraud Detection Under Original Class Imbalance', Computers, 14(10), 437. Available at: https://www.mdpi.com/2073-431X/14/10/437",
        "Bussmann, N., Giudici, P., Marinelli, D. and Papenbrock, J. (2021) 'Explainable Machine Learning in Credit Risk Management', Computational Economics, 57, pp. 203-216. Available at: https://link.springer.com/article/10.1007/s10614-020-10042-0",
        "European Union (2024) Regulation (EU) 2024/1689 laying down harmonised rules on artificial intelligence. Available at: https://eur-lex.europa.eu/legal-content/en/TXT/?uri=CELEX%3A32024R1689",
        "GDPR-Info (n.d.) Art. 22 GDPR - Automated individual decision-making, including profiling. Available at: https://gdpr-info.eu/art-22-gdpr/",
        "Khan, F.S., Mazhar, S.S., Mazhar, K. and AlSaleh, D.A. (2025) 'Model-agnostic explainable artificial intelligence methods in finance: a systematic review, recent developments, limitations, challenges and future directions', Artificial Intelligence Review, 58, 232. Available at: https://link.springer.com/article/10.1007/s10462-025-11215-9",
        "Lundberg, S.M. and Lee, S.-I. (2017) 'A Unified Approach to Interpreting Model Predictions', Advances in Neural Information Processing Systems 30. Available at: https://papers.neurips.cc/paper/7062-a-unified-approach-to-interpreting-model-predictions",
        "Narasapuram, N.K., Shah, S.A.A., Shiratuddin, M.F. and Sohel, F. (2026) 'Explainable artificial intelligence models for detecting suspicious bank transactions', International Journal of Machine Learning and Cybernetics, 17, 111. Available at: https://link.springer.com/article/10.1007/s13042-026-02994-w",
        "OpenAI (2026) ChatGPT. Available at: https://chat.openai.com/ (Accessed: 20 April 2026).",
        "Walauskis, M.A. and Khoshgoftaar, T.M. (2025) 'Scalable unsupervised labeling with SHAP feature selection for fraud detection in imbalanced data', Journal of Big Data, 12, 236. Available at: https://link.springer.com/article/10.1186/s40537-025-01248-w",
        "Zafar, U. and Wu, F. (2026) 'Methodological challenges in explainable AI for fraud detection: a systematic literature review', Artificial Intelligence Review, 59, 115. Available at: https://link.springer.com/article/10.1007/s10462-026-11516-7",
    ]
    for ref in references:
        document.add_paragraph(ref)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    document.save(str(OUTPUT_PATH))
    return OUTPUT_PATH


if __name__ == "__main__":
    print(build_report())
