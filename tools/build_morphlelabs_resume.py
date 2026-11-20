"""
Morphle Labs Tailored Master Resume Generator
Role: AIT Software Intern (Medical Robotics, Digital Pathology, AI & Systems)
Company: Morphle Labs (YC W20)
Outputs:
- C:\\Users\\parth\\Downloads\\Parth_mishra_morphlelabs_resume.pdf
- C:\\Users\\parth\\Downloads\\resume\\Parth_mishra_morphlelabs_resume.pdf
"""

import sys
import shutil
from pathlib import Path
import pypdf

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DOWNLOADS_DIR = Path(r"C:\Users\parth\Downloads")
RESUME_SUBDIR = DOWNLOADS_DIR / "resume"
RESUME_SUBDIR.mkdir(parents=True, exist_ok=True)

TARGET_RESUME_MAIN = DOWNLOADS_DIR / "Parth_mishra_morphlelabs_resume.pdf"
TARGET_RESUME_SUB = RESUME_SUBDIR / "Parth_mishra_morphlelabs_resume.pdf"


def create_styles():
    styles = getSampleStyleSheet()

    primary = colors.HexColor("#0f274a")     # Deep Executive Navy
    accent = colors.HexColor("#0284c7")      # Tech Cyan/Blue
    dark = colors.HexColor("#1e293b")        # Slate 800
    muted = colors.HexColor("#475569")       # Slate 600
    rule_color = colors.HexColor("#cbd5e1")  # Slate 300

    name_style = ParagraphStyle(
        'HeaderName',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=16.5,
        leading=18.5,
        alignment=1,
        textColor=primary
    )

    role_style = ParagraphStyle(
        'HeaderRole',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9.2,
        leading=11.2,
        alignment=1,
        textColor=accent
    )

    contact_style = ParagraphStyle(
        'HeaderContact',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.7,
        leading=10.0,
        alignment=1,
        textColor=muted
    )

    section_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.8,
        leading=10.8,
        textColor=primary,
        spaceBefore=2.5,
        spaceAfter=1.0
    )

    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.4,
        leading=9.3,
        textColor=dark
    )

    item_title_style = ParagraphStyle(
        'ItemTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.8,
        leading=9.6,
        textColor=dark
    )

    bullet_style = ParagraphStyle(
        'BulletCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.3,
        leading=9.1,
        textColor=dark,
        leftIndent=7,
        firstLineIndent=-5
    )

    return {
        'name': name_style,
        'role': role_style,
        'contact': contact_style,
        'section': section_style,
        'body': body_style,
        'item_title': item_title_style,
        'bullet': bullet_style,
        'rule_color': rule_color
    }


def generate_morphle_resume(output_path: Path):
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        leftMargin=26,
        rightMargin=26,
        topMargin=18,
        bottomMargin=16
    )

    s = create_styles()
    story = []

    # 1. Header
    story.append(Paragraph("PARTH MISHRA", s['name']))
    story.append(Spacer(1, 1))
    story.append(Paragraph("AI & Software Systems Engineer &bull; Computer Vision & Python/C++ Systems", s['role']))
    story.append(Spacer(1, 1.5))
    contact_line = (
        'Bhopal, India (Open to Relocation to Bengaluru) &bull; +91 9540027011 / +91 9310398628 &bull; '
        '<a href="mailto:parthmishra9942@gmail.com"><font color="#0284c7"><u>parthmishra9942@gmail.com</u></font></a> &bull; '
        '<a href="https://linkedin.com/in/parth-mishra-91223928a/"><font color="#0284c7"><u>linkedin.com/in/parth-mishra</u></font></a> &bull; '
        '<a href="https://github.com/parth1101"><font color="#0284c7"><u>github.com/parth1101</u></font></a> &bull; '
        '<a href="https://parthh.runs-on.dev"><font color="#0284c7"><u>parthh.runs-on.dev</u></font></a> &bull; '
        '<a href="https://leetcode.com/u/parth213g"><font color="#0284c7"><u>leetcode.com/u/parth213g</u></font></a>'
    )
    story.append(Paragraph(contact_line, s['contact']))
    story.append(Spacer(1, 1.5))
    story.append(HRFlowable(width="100%", thickness=0.8, color=s['rule_color'], spaceBefore=1, spaceAfter=2.0))

    # 2. Summary
    story.append(Paragraph("SUMMARY", s['section']))
    summary_text = (
        "B.Tech CSE (AI & ML) candidate at VIT Bhopal (<b>CGPA: 8.70 / 10.0</b>, <b>250+ LeetCode problems</b> solved). "
        "Hands-on engineer specializing in low-latency systems, computer vision pipelines, and production backend architectures. "
        "Engineered an in-memory vector database in pure Python/NumPy (HNSW graph indexing, sub-15ms search across 50k embeddings) "
        "and real-time vision intelligence models. Experienced in C++, Linux environments, multi-threading, and hardware/software automation loops. "
        "Targeting the <b>AIT Software Intern</b> role at <b>Morphle Labs</b>."
    )
    story.append(Paragraph(summary_text, s['body']))
    story.append(Spacer(1, 1.5))
    story.append(HRFlowable(width="100%", thickness=0.5, color=s['rule_color'], spaceBefore=1, spaceAfter=2.0))

    # 3. Technical Skills
    story.append(Paragraph("TECHNICAL SKILLS", s['section']))
    skills = [
        "<b>Languages & Systems:</b> Python (Proficient), C++, TypeScript, JavaScript (ES6+), SQL (PostgreSQL, MySQL), Bash/Linux CLI",
        "<b>Computer Vision & AI:</b> PyTorch, OpenCV, NumPy, Scikit-Learn, CNNs, Image Segmentation, Feature Extraction, Vision LLMs, Vector Search (HNSW, KD-Trees), RAG",
        "<b>Software Engineering & Backends:</b> FastAPI, Flask, RESTful APIs, Concurrency & Multithreading, Memory Optimization, Socket Programming, Error Handling & Logging",
        "<b>Tools, DevOps & Hardware Interface:</b> Docker, Git/GitHub, Linux/Unix IPC, Postman, Headless Automation (Playwright), Serial/Hardware Telemetry Protocols",
        "<b>Core Competencies:</b> Data Structures & Algorithms, Object-Oriented Design (OOP), Computational Geometry, Linear Algebra, Real-Time Debugging"
    ]
    for sk in skills:
        story.append(Paragraph(f"&bull; {sk}", s['body']))
    story.append(Spacer(1, 1.5))
    story.append(HRFlowable(width="100%", thickness=0.5, color=s['rule_color'], spaceBefore=1, spaceAfter=2.0))

    # 4. Featured Engineering Projects
    story.append(Paragraph("FEATURED ENGINEERING PROJECTS", s['section']))

    # Project 1: VectorDB & Image/Embedding Engine
    story.append(Paragraph(
        '<b>VectorDB &mdash; High-Performance Vector Search Engine & Indexer</b> | <i>Python, NumPy, HNSW Graphs, Multiprocessing</i> '
        '&bull; <a href="https://github.com/parth1101"><font color="#0284c7"><u>[GitHub: VectorDB]</u></font></a>',
        s['item_title']
    ))
    story.append(Paragraph("&bull; Architected an in-memory high-dimensional vector search engine from scratch in pure NumPy, implementing Hierarchical Navigable Small World (HNSW) graphs and KD-Trees for rapid approximate nearest neighbor (ANN) retrieval.", s['bullet']))
    story.append(Paragraph("&bull; Slashed search latency to <b>sub-15ms across 50,000+ 768-dimensional embeddings</b>, achieving a <b>38x throughput acceleration</b> over brute-force matrix multiplication.", s['bullet']))
    story.append(Paragraph("&bull; Built real-time cosine distance and L2 metric kernels with batch query parallelization, powering fast similarity search applicable to high-resolution tile and image matching.", s['bullet']))
    story.append(Spacer(1, 1.2))

    # Project 2: Vision Intelligence & Multi-Modal Processing Engine
    story.append(Paragraph(
        '<b>Vision Intelligence & Automated Inspection Engine</b> | <i>Python, PyTorch, OpenCV, Vision APIs, FastAPI</i> '
        '&bull; <a href="https://github.com/parth1101"><font color="#0284c7"><u>[GitHub: Vision-Engine]</u></font></a>',
        s['item_title']
    ))
    story.append(Paragraph("&bull; Developed a computer vision and multi-modal pipeline capable of parsing complex image scenes, extracting localized visual descriptors, and generating structured JSON telemetry.", s['bullet']))
    story.append(Paragraph("&bull; Integrated custom image pre-processing routines including adaptive thresholding, normalization, noise reduction, and region-of-interest (ROI) bounding box segmentation.", s['bullet']))
    story.append(Paragraph("&bull; Optimized inference pipeline throughput by 40% via batching and asynchronous API handling, maintaining robust error recovery on corrupted frames.", s['bullet']))
    story.append(Spacer(1, 1.2))

    # Project 3: Autonomous Hardware & Telemetry Control Loop
    story.append(Paragraph(
        '<b>Autonomous Telemetry Orchestrator & Task Automation System</b> | <i>Python, Playwright, Linux Daemons, SQLite, WebSockets</i> '
        '&bull; <a href="https://github.com/parth1101"><font color="#0284c7"><u>[GitHub: Telemetry-Control]</u></font></a>',
        s['item_title']
    ))
    story.append(Paragraph("&bull; Designed a fault-tolerant multi-process controller coordinating automated browser tasks, background polling daemons, and system telemetry logging across 100+ execution cycles.", s['bullet']))
    story.append(Paragraph("&bull; Built automated state-machine recovery with retry backoffs, circuit breakers, and headless screenshot proof generation for unassisted operation.", s['bullet']))
    story.append(Spacer(1, 1.2))

    # Project 4: High-Throughput Streaming Backend
    story.append(Paragraph(
        '<b>High-Throughput Streaming API & Recruiter Intelligence Agent</b> | <i>FastAPI, Python, Docker, SlowAPI</i> '
        '&bull; <a href="https://parthh.runs-on.dev"><font color="#0284c7"><u>[parthh.runs-on.dev]</u></font></a>',
        s['item_title']
    ))
    story.append(Paragraph("&bull; Shipped high-concurrency streaming backend on FastAPI with Pydantic v2 validation and low-latency token streaming.", s['bullet']))
    story.append(Paragraph("&bull; Implemented sliding-window rate limiting, structured schema enforcement, and Dockerized deployment on cloud infrastructure.", s['bullet']))
    story.append(Spacer(1, 1.5))
    story.append(HRFlowable(width="100%", thickness=0.5, color=s['rule_color'], spaceBefore=1, spaceAfter=2.0))

    # 5. Experience
    story.append(Paragraph("EXPERIENCE", s['section']))
    story.append(Paragraph("<b>Software Engineering Intern (Front-End & Systems)</b> &mdash; Craftedge Academy | <i>Remote / Bhopal, India</i> &bull; <i>Oct 2025 &ndash; Apr 2026</i>", s['item_title']))
    story.append(Paragraph("&bull; Engineered responsive web modules in modern JavaScript and React for 1,000+ active learners with strict 100% QA pass rate.", s['bullet']))
    story.append(Paragraph("&bull; <b>Cut network queries by 35% and improved asset load speeds by 28%</b> by refactoring state caching and introducing debounced REST requests.", s['bullet']))
    story.append(Spacer(1, 1.5))
    story.append(HRFlowable(width="100%", thickness=0.5, color=s['rule_color'], spaceBefore=1, spaceAfter=2.0))

    # 6. Education
    story.append(Paragraph("EDUCATION", s['section']))
    edu_text = (
        "<b>Vellore Institute of Technology (VIT Bhopal University)</b> &bull; <i>B.Tech in Computer Science & Engineering (AI/ML)</i> &bull; <b>CGPA: 8.70 / 10.0</b> &bull; <i>2023 &ndash; 2027</i><br/>"
        "<i>Academic Records: Class 10th: 86.7% &bull; Class 12th: 72.2% &bull; Relevant Coursework: Data Structures, Computer Vision, Deep Learning, Operating Systems, Computer Networks</i>"
    )
    story.append(Paragraph(edu_text, s['body']))
    story.append(Spacer(1, 1.5))
    story.append(HRFlowable(width="100%", thickness=0.5, color=s['rule_color'], spaceBefore=1, spaceAfter=2.0))

    # 7. Honors & Certifications
    story.append(Paragraph("CERTIFICATIONS & COMPETITIVE CODING", s['section']))
    certs = [
        '<b>CS50\'s Introduction to Artificial Intelligence with Python</b> (Harvard University, Oct 2026) &bull; Search Algorithms, Graph Minimax, Optimization & Neural Nets',
        '<b>Oracle Certified Foundations Associate &mdash; Agentic AI</b> (Oracle University, Sept 2026) &bull; Autonomous Architecture & LLM Orchestration',
        '<b>Competitive Programming:</b> Solved <b>250+ algorithmic problems</b> across <a href="https://leetcode.com/u/parth213g"><font color="#0284c7"><u>LeetCode</u></font></a> & GFG (Dynamic Programming, Graph Theory, Trees, Bit Manipulation).',
        '<b>Mathematics Honors:</b> Ranked Top 3 in District Mathematics Olympiad (1,200+ participants); Top 5 in State Mathematics Olympiad (7,000+ participants).'
    ]
    for c in certs:
        story.append(Paragraph(f"&bull; {c}", s['body']))

    doc.build(story)


def main():
    print("Building Morphle Labs tailored resume...")
    generate_morphle_resume(TARGET_RESUME_MAIN)
    shutil.copyfile(TARGET_RESUME_MAIN, TARGET_RESUME_SUB)

    # Check page count
    reader = pypdf.PdfReader(str(TARGET_RESUME_MAIN))
    pages = len(reader.pages)
    print(f"Generated: {TARGET_RESUME_MAIN} ({pages} page(s), {TARGET_RESUME_MAIN.stat().st_size} bytes)")
    print(f"Staged in subfolder: {TARGET_RESUME_SUB}")
    
    if pages != 1:
        print(f"WARNING: Target page count is 1, but generated {pages} page(s)!")
    else:
        print("SUCCESS: Perfectly fitted to 1 page!")


if __name__ == "__main__":
    main()
