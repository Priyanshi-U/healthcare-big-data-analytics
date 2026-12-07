"""Create the final CSN-443 healthcare analytics report."""

from pathlib import Path
import textwrap

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "report"
FIG_DIR = REPORT_DIR / "figures"
OUT = REPORT_DIR / "Healthcare_Dataset_Analysis_Report.docx"


def shade(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def borders(cell, color: str = "D9D9D9") -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    border = tc_pr.first_child_found_in("w:tcBorders")
    if border is None:
        border = OxmlElement("w:tcBorders")
        tc_pr.append(border)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = "w:" + edge
        element = border.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            border.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def cell_text(cell, text: str, bold: bool = False, color: str = "000000", size: int = 10) -> None:
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(str(text))
    run.bold = bold
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string(color)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def add_table(doc: Document, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.autofit = True
    for i, header in enumerate(headers):
        cell_text(table.rows[0].cells[i], header, bold=True, color="FFFFFF", size=9)
        shade(table.rows[0].cells[i], "1F4E78")
    for row_index, row in enumerate(rows):
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cell_text(cells[i], value, size=9)
            if row_index % 2 == 1:
                shade(cells[i], "F2F6FA")
    for row in table.rows:
        for cell in row.cells:
            borders(cell)
    if widths:
        for row in table.rows:
            for index, width in enumerate(widths):
                row.cells[index].width = Inches(width)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def add_caption(doc: Document, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run(text)
    r.italic = True
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(80, 80, 80)


def add_figure(doc: Document, path: Path, caption: str, width: float = 6.3):
    if path.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(path), width=Inches(width))
        add_caption(doc, caption)


def add_bullets(doc: Document, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(3)
        p.add_run(item)


def make_architecture():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    path = FIG_DIR / "architecture.png"
    fig, ax = plt.subplots(figsize=(12, 5.5), dpi=180)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5.5)
    ax.axis("off")
    boxes = [
        (0.3, 3.4, 2.1, 1.0, "Healthcare CSV\n101,763 records", "DDEBF7"),
        (3.0, 3.4, 2.1, 1.0, "Python and pandas\nCleaning baseline", "E2F0D9"),
        (5.7, 3.4, 2.1, 1.0, "HDFS\nDistributed storage", "FFF2CC"),
        (8.4, 3.4, 2.8, 1.0, "Hadoop MapReduce\nMapper and reducer", "FCE4D6"),
        (4.35, 1.0, 3.0, 1.0, "Apache Spark\nPySpark analysis", "E4DFEC"),
        (8.4, 1.0, 2.8, 1.0, "Results and charts\nReport and dashboard", "D9EAD3"),
    ]
    for x, y, w, h, label, color in boxes:
        patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03,rounding_size=0.08", linewidth=1.2, edgecolor="#1F4E78", facecolor="#" + color)
        ax.add_patch(patch)
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=10, weight="bold", color="#1F1F1F")
    arrows = [((2.4, 3.9), (3.0, 3.9)), ((5.1, 3.9), (5.7, 3.9)), ((7.8, 3.9), (8.4, 3.9)), ((6.75, 3.4), (6.0, 2.0)), ((7.35, 1.5), (8.4, 1.5))]
    for start, end in arrows:
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle="->", mutation_scale=15, linewidth=1.4, color="#1F4E78"))
    ax.text(6.0, 5.0, "Healthcare Big Data Analytics Pipeline", ha="center", fontsize=15, weight="bold")
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def make_benchmark_chart():
    path = FIG_DIR / "benchmark.png"
    engines = ["pandas", "Hadoop\nStreaming", "Apache\nSpark"]
    seconds = [0.29, 1.65, 45.75]
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=180)
    bars = ax.bar(engines, seconds, color=["#2563EB", "#F59E0B", "#7C3AED"])
    ax.set_title("Processing Time Comparison")
    ax.set_ylabel("Execution time in seconds")
    ax.grid(axis="y", alpha=0.25)
    for bar, value in zip(bars, seconds):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1, f"{value:.2f}", ha="center", va="bottom", fontsize=9)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def set_document_defaults(doc: Document):
    section = doc.sections[0]
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.08
    for style_name, size in [("Title", 24), ("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 11)]:
        style = styles[style_name]
        style.font.name = "Aptos Display" if style_name == "Title" else "Aptos"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)


def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    p.paragraph_format.space_before = Pt(10 if level == 1 else 6)
    p.paragraph_format.space_after = Pt(5)
    return p


def add_para(doc, text, bold_lead=None):
    p = doc.add_paragraph()
    if bold_lead and text.startswith(bold_lead):
        p.add_run(bold_lead).bold = True
        p.add_run(text[len(bold_lead):])
    else:
        p.add_run(text)
    return p


def create_report():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    arch = make_architecture()
    benchmark = make_benchmark_chart()
    doc = Document()
    set_document_defaults(doc)

    # Cover page
    p = doc.add_paragraph(style="Title")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("Healthcare Dataset Analysis Using HDFS Hadoop MapReduce and Apache Spark")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    r = p.add_run("CSN443 Big Data Analytics")
    r.bold = True
    r.font.size = Pt(15)
    r.font.color.rgb = RGBColor(31, 78, 121)
    for line in [
        "ODD Semester 2026",
        "Student Name: Priyanshi Upadhyay",
        "SAP ID: ____________________",
        "Section: ____________________",
        "Project Chosen: Project 8 - Healthcare Dataset Analysis",
        "Group Member: Priyanshi Upadhyay",
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(5)
        p.add_run(line).font.size = Pt(12)
    doc.add_paragraph("\n")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("Submitted as a Big Data Analytics project report").italic = True
    doc.add_page_break()

    add_heading(doc, "Abstract", 1)
    add_para(doc, "This project analyses anonymized hospital encounter records using a complete Big Data workflow. The UCI Diabetes 130 US Hospitals dataset contains 101,763 usable encounters after cleaning. The project stores the cleaned data in HDFS, processes it with Hadoop Streaming MapReduce and Apache Spark, compares the results with a pandas baseline, and presents the findings through a Streamlit dashboard. The analysis identifies age-group patterns, gender distribution, readmission categories, average hospital stay, and diagnosis-code frequencies. All three processing approaches produced consistent readmission counts. The benchmark demonstrates that pandas is fastest for this small single-machine dataset, while HDFS, MapReduce, and Spark provide the architecture needed for larger datasets and distributed processing.")
    add_para(doc, "The project is intended for academic demonstration and not for making medical decisions about individual patients.")

    add_heading(doc, "1 Problem Definition and System Design", 1)
    add_heading(doc, "1.1 Problem Statement", 2)
    add_para(doc, "Healthcare organisations generate large volumes of patient, admission, treatment, laboratory, and readmission records. Analysing these records manually is difficult because the data contains many categorical and numerical fields, missing values, and repeated hospital encounters. The objective of this project is to design a scalable analytics pipeline that identifies useful healthcare patterns from anonymized hospital records using HDFS, Hadoop MapReduce, and Apache Spark.")
    add_heading(doc, "1.2 Objectives", 2)
    add_bullets(doc, [
        "Store the cleaned healthcare dataset in HDFS.",
        "Use Hadoop Streaming MapReduce to count patients by age group, gender, readmission category, and diagnosis code.",
        "Use PySpark to perform scalable grouping, aggregation, and ranking operations.",
        "Study readmission patterns and average hospital stay.",
        "Compare pandas, Hadoop Streaming, and Spark execution times.",
        "Present results using tables, graphs, and a clear interpretation.",
    ])
    add_heading(doc, "1.3 Why This Is a Big Data Problem", 2)
    add_table(doc, ["Characteristic", "Evidence in this project", "Design response"], [
        ("Volume", "101,763 hospital encounter records and 23 analysis columns", "Use HDFS and distributed processing tools"),
        ("Variety", "Categorical, numerical, coded diagnosis, and readmission fields", "Use schema inference, cleaning, grouping, and aggregation"),
        ("Veracity", "Missing values, unknown categories, and invalid gender entries", "Replace unknown values and document assumptions"),
        ("Scalability", "The workflow can scale to larger datasets", "Use HDFS, MapReduce, and Spark"),
    ], widths=[1.2, 3.0, 2.1])
    add_heading(doc, "1.4 System Architecture", 2)
    add_figure(doc, arch, "Figure 1 System architecture for the healthcare analytics pipeline", 6.35)
    add_para(doc, "The raw CSV is first cleaned with Python and pandas. The cleaned file is then uploaded to HDFS. Hadoop Streaming reads the HDFS file through a mapper and reducer, while PySpark reads the same HDFS file and creates grouped result datasets. The final outputs are used for charts, benchmark comparison, and the written report.")
    add_heading(doc, "1.5 Assumptions and Constraints", 2)
    add_bullets(doc, [
        "The dataset is anonymized and is used only for educational analysis.",
        "A hospital encounter is treated as one analytical record; repeated encounters for one patient are not automatically removed.",
        "Diagnosis values are ICD-9-style codes and are reported as codes unless a validated code dictionary is applied.",
        "The Hadoop and Spark executions run on a single Windows machine in local mode, so the benchmark demonstrates the processing model rather than a multi-node production cluster.",
        "The dataset is historical and does not represent current hospital activity or the full population.",
    ])

    add_heading(doc, "2 Data Processing and Algorithm Implementation", 1)
    add_heading(doc, "2.1 Dataset Description", 2)
    add_para(doc, "The selected dataset is the Diabetes 130 US Hospitals dataset from the UCI Machine Learning Repository. It represents ten years of clinical care from 130 US hospitals and contains hospital encounter records for patients diagnosed with diabetes. The original file contains 101,766 records and 50 columns. After removing three records with invalid gender values, the cleaned analysis file contains 101,763 records and 23 selected columns.")
    add_table(doc, ["Field", "Meaning", "Use in analysis"], [
        ("encounter_id", "Unique hospital encounter identifier", "Record validation"),
        ("age", "Age interval of the patient", "Age-group distribution"),
        ("gender", "Patient gender", "Gender-wise counts"),
        ("time_in_hospital", "Number of days in hospital", "Average stay calculation"),
        ("diag_1", "Primary diagnosis code", "Diagnosis frequency"),
        ("readmitted", "Readmission outcome", "Readmission analysis"),
        ("num_lab_procedures", "Number of laboratory procedures", "Healthcare activity indicator"),
        ("num_medications", "Number of medications", "Treatment complexity indicator"),
    ], widths=[1.7, 2.6, 2.0])
    add_heading(doc, "2.2 Data Cleaning", 2)
    add_para(doc, "The cleaning program reads the raw CSV with pandas, treats question marks as missing values, selects the fields required for analysis, removes records with invalid gender, converts age intervals into readable labels, and creates a readable readmission_status field. Missing categorical values are represented as Unknown so that records are not silently lost during grouping.")
    add_para(doc, "The main transformations are:")
    add_bullets(doc, [
        "[70-80) becomes 70-80 years.",
        "NO becomes Not readmitted.",
        ">30 becomes Readmitted after 30 days.",
        "<30 becomes Readmitted within 30 days.",
        "Question-mark values become Unknown.",
    ])
    add_heading(doc, "2.3 HDFS Implementation", 2)
    add_para(doc, "HDFS was used as the storage layer. The cleaned dataset was placed in /healthcare_project/input/healthcare_cleaned.csv. HDFS provided the project with a Hadoop-compatible storage location and allowed both MapReduce and Spark to read the same input dataset.")
    add_para(doc, "The main HDFS operations were:")
    add_table(doc, ["Operation", "Command purpose"], [
        ("mkdir", "Create the healthcare project input directory in HDFS"),
        ("put", "Upload the cleaned CSV from the local computer to HDFS"),
        ("ls", "Verify the HDFS file and its size"),
        ("cat", "Display MapReduce or Spark result files"),
    ], widths=[1.2, 5.1])
    add_figure(doc, ROOT / "upload" / "Screenshot 2026-11-22 021546.png",
               "Execution screenshot 1 HDFS input file successfully stored", 6.3)
    add_heading(doc, "2.4 Hadoop Streaming MapReduce", 2)
    add_para(doc, "The mapper reads each CSV record and emits key-value pairs. For example, a female patient produces gender|Female followed by 1. The reducer receives sorted keys and adds all values for each key. The same mapper and reducer were first tested locally and then executed through Hadoop Streaming using the HDFS input file.")
    add_table(doc, ["Component", "Function"], [
        ("Mapper", "Reads one healthcare record and emits category-value pairs such as age_group|70-80 years and 1."),
        ("Shuffle and sort", "Groups identical keys before reduction."),
        ("Reducer", "Adds the values for each key and produces the final count."),
        ("Output", "Stores the result in an HDFS MapReduce output directory."),
    ], widths=[1.5, 4.8])
    add_figure(doc, ROOT / "upload" / "Screenshot 2026-11-22 022213.png",
               "Execution screenshot 2 Hadoop MapReduce aggregated output", 6.3)
    add_heading(doc, "2.5 Apache Spark Implementation", 2)
    add_para(doc, "The PySpark program reads the cleaned CSV from HDFS, infers the schema, casts the hospital-stay field to a numeric type, and performs groupBy and aggregation operations. It writes separate result directories for age groups, gender, readmission categories, average stay, and the top ten diagnosis codes.")
    add_figure(doc, ROOT / "upload" / "Screenshot 2026-11-22 022648.png",
               "Execution screenshot 3 Apache Spark analysis output", 6.3)
    add_heading(doc, "2.6 Edge Cases and Data Quality", 2)
    add_bullets(doc, [
        "Invalid gender values were excluded from gender analysis.",
        "Missing categorical values were retained as Unknown.",
        "Diagnosis codes were treated as categorical identifiers rather than medical diagnoses in plain language.",
        "The analysis checks record counts and compares identical readmission totals across engines.",
    ])

    add_heading(doc, "3 Results Analysis and Performance Evaluation", 1)
    add_heading(doc, "3.1 Basic Healthcare Findings", 2)
    add_table(doc, ["Readmission category", "Records", "Average stay in days"], [
        ("Not readmitted", "54,861", "4.25"),
        ("Readmitted after 30 days", "35,545", "4.50"),
        ("Readmitted within 30 days", "11,357", "4.77"),
    ], widths=[2.6, 1.5, 2.2])
    add_para(doc, "The readmission results show that most encounters were not followed by readmission. The group readmitted within 30 days had the highest average hospital stay at 4.77 days, compared with 4.25 days for encounters with no readmission. This is an association in the dataset and should not be interpreted as a medical causal conclusion.")
    add_figure(doc, ROOT / "results" / "pandas" / "age_group_counts.png", "Figure 2 Hospital encounters by age group")
    add_figure(doc, ROOT / "results" / "pandas" / "gender_counts.png", "Figure 3 Hospital encounters by gender")
    add_figure(doc, ROOT / "results" / "pandas" / "readmission_counts.png", "Figure 4 Readmission category counts")
    add_figure(doc, ROOT / "results" / "pandas" / "average_stay_by_readmission.png", "Figure 5 Average hospital stay by readmission category")
    # Keep the performance table together instead of splitting it across pages.
    doc.add_page_break()
    add_heading(doc, "3.2 Performance Comparison", 2)
    add_table(doc, ["Engine", "Records processed", "Time in seconds"], [
        ("pandas", "101,763", "0.29"),
        ("Hadoop Streaming local test", "101,763", "1.65"),
        ("Apache Spark", "101,763", "45.75"),
    ], widths=[2.8, 1.8, 1.7])
    add_figure(doc, benchmark, "Figure 6 Processing time comparison", 5.8)
    add_figure(doc, ROOT / "upload" / "Screenshot 2026-11-22 023003.png",
               "Execution screenshot 4 performance benchmark output", 6.3)
    add_para(doc, "pandas is fastest for this dataset because the file is small enough to fit comfortably on one computer and pandas has low startup overhead. Hadoop Streaming and Spark take longer in local mode because they start processing services and create additional execution stages. The exact time can vary slightly between runs because of machine load, but all three methods processed 101,763 records. This does not invalidate the Big Data technologies: their main advantage is distributed scalability, fault tolerance, and the ability to process much larger data across multiple machines.")
    add_heading(doc, "3.3 Correctness Check", 2)
    add_para(doc, "The readmission counts were identical across the pandas, MapReduce, and Spark implementations: 54,861 not readmitted, 35,545 readmitted after 30 days, and 11,357 readmitted within 30 days. Matching outputs indicate that the aggregation logic was implemented consistently across the three engines.")

    add_heading(doc, "4 Code Quality Documentation and Presentation", 1)
    add_heading(doc, "4.1 Project Structure", 2)
    add_table(doc, ["Path", "Purpose"], [
        ("data/raw", "Original UCI dataset files"),
        ("data/processed", "Cleaned healthcare CSV"),
        ("scripts/01_prepare_data.py", "Cleaning and transformation"),
        ("scripts/02_basic_analysis.py", "Pandas analysis and graphs"),
        ("scripts/03_mapper.py", "Hadoop Streaming mapper"),
        ("scripts/04_reducer.py", "Hadoop Streaming reducer"),
        ("scripts/06_spark_analysis.py", "PySpark batch analysis"),
        ("scripts/07_benchmark.py", "Engine performance comparison"),
        ("app.py", "Interactive Streamlit dashboard"),
        ("run_dashboard.bat", "One-click dashboard launcher"),
        ("results", "Tables, graphs, and benchmark output"),
    ], widths=[2.8, 3.5])
    add_heading(doc, "4.2 Interactive Dashboard", 2)
    add_para(doc, "The project includes an interactive Streamlit dashboard in app.py. It provides KPI cards, age and gender filters, readmission charts, average-stay analysis, benchmark comparison, and a methodology tab. The dashboard reads the cleaned local CSV and saved result files, so it can be demonstrated without changing the HDFS data.")
    add_heading(doc, "4.3 Reproducibility", 2)
    add_para(doc, "The project can be reproduced by installing the libraries in requirements.txt, running the preparation program, starting HDFS, uploading the cleaned CSV, executing the Hadoop Streaming job, and running the PySpark and benchmark programs. The output directories and filenames make it possible to verify every stage of the workflow.")
    add_heading(doc, "4.4 Limitations", 2)
    add_bullets(doc, [
        "The benchmark uses one computer and local execution, not a multi-node cluster.",
        "Spark startup overhead is large relative to this dataset size.",
        "The dataset is historical and limited to diabetic hospital encounters from the source collection.",
        "The results describe patterns in the sample and do not establish medical causality.",
        "Diagnosis codes are not converted into descriptive disease names without an external validated mapping.",
    ])

    add_heading(doc, "5 Conclusion", 1)
    add_para(doc, "This project successfully demonstrates an end-to-end healthcare Big Data analytics pipeline. The dataset was cleaned with Python, stored in HDFS, processed using Hadoop Streaming MapReduce and Apache Spark, and validated against a pandas baseline. The analysis found that the 70-80 years group had the most encounters, female records were more numerous than male records, and the within-30-days readmission group had the highest average hospital stay. The identical readmission totals across engines provide a correctness check. The benchmark also demonstrates an important Big Data principle: a single-machine tool can be faster for small data, while distributed tools provide the architecture needed for larger and more complex datasets.")
    add_para(doc, "Future work could include running the pipeline on a multi-node YARN cluster, adding Hive tables, mapping diagnosis codes to validated disease categories, creating a real-time admission stream, and extending the dashboard with authorised-user access and live cluster monitoring.")

    add_heading(doc, "References", 1)
    add_para(doc, "Clore J, Cios K, DeShazo J, and Strack B. Diabetes 130 US Hospitals for Years 1999-2008. UCI Machine Learning Repository. DOI 10.24432/C5230J.")
    add_para(doc, "Apache Software Foundation. Hadoop Streaming Documentation. https://hadoop.apache.org/docs/current/hadoop-streaming/HadoopStreaming.html")
    add_para(doc, "Apache Software Foundation. Apache Spark Documentation. https://spark.apache.org/docs/latest/")
    add_para(doc, "CSN443 Big Data Analytics Project Guide, ODD Semester 2026.")

    add_heading(doc, "Appendix A Anticipated Viva Questions", 1)
    viva = [
        ("Why is HDFS used?", "HDFS provides distributed, block-based storage and allows Hadoop tools to read large files efficiently."),
        ("What does the mapper do?", "It reads an input record and emits a key-value pair such as readmission|Not readmitted and 1."),
        ("What does the reducer do?", "It sums values belonging to the same key."),
        ("Why is pandas faster here?", "The dataset fits on one computer, so Spark and Hadoop startup overhead is greater than their processing benefit."),
        ("Why use Spark if pandas is faster?", "Spark is designed to scale across larger datasets and multiple machines."),
        ("What does readmitted within 30 days mean?", "The source dataset records that the encounter was followed by readmission within 30 days."),
        ("Can this project make medical decisions?", "No. It is an educational analysis of anonymized historical data, not a clinical decision system."),
    ]
    add_table(doc, ["Question", "Answer"], viva, widths=[2.4, 3.9])

    doc.core_properties.title = "Healthcare Dataset Analysis Using HDFS Hadoop MapReduce and Apache Spark"
    doc.core_properties.subject = "CSN443 Big Data Analytics project report"
    doc.core_properties.author = "Priyanshi Upadhyay"
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    create_report()
