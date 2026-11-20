"""
Master Resume Builder for Parth Mishra
Generates elite, ATS-optimized 1-page PDF resumes for:
1. AI & Machine Learning Engineer (Parth_Mishra_Resume_AI.pdf)
2. Full-Stack & Systems Engineer (Parth_Mishra_Resume_FullStack.pdf)

Crafted with high-impact engineering phrasing, quantified XYZ metrics,
full clickable hyperlink annotations, and pixel-perfect 1-page ReportLab layout.
Official Domain: https://parthh.runs-on.dev
"""

import os
import sys
import shutil
from pathlib import Path
import pypdf

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

DOWNLOADS_DIR = Path(r"C:\Users\parth\Downloads")
CV_DIR = Path(r"C:\Users\parth\Documents\my-job-search\documents\cv")
RESUME_REPO_DIR = Path(r"C:\Users\parth\develop\resume")
CV_DIR.mkdir(parents=True, exist_ok=True)


def create_styles():
    styles = getSampleStyleSheet()
    
    # Custom Palette
    primary = colors.HexColor("#0f274a")     # Deep Executive Navy
    accent = colors.HexColor("#0284c7")      # Tech Cyan/Blue
    dark = colors.HexColor("#1e293b")        # Slate 800
    muted = colors.HexColor("#475569")       # Slate 600
    rule_color = colors.HexColor("#cbd5e1")  # Slate 300

    name_style = ParagraphStyle(
        'HeaderName',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=17,
        leading=19,
        alignment=1, # Center
        textColor=primary
    )
    
    role_style = ParagraphStyle(
        'HeaderRole',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9.5,
        leading=11.5,
        alignment=1,
        textColor=accent
    )

    contact_style = ParagraphStyle(
        'HeaderContact',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.8,
        leading=10.2,
        alignment=1,
        textColor=muted
    )

    section_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9.0,
        leading=11.0,
        textColor=primary,
        spaceBefore=3.0,
        spaceAfter=1.2
    )

    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.6,
        leading=9.5,
        textColor=dark
    )

    item_title_style = ParagraphStyle(
        'ItemTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.9,
        leading=9.8,
        textColor=dark
    )

    bullet_style = ParagraphStyle(
        'BulletCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.5,
        leading=9.4,
        textColor=dark,
        leftIndent=8,
        firstLineIndent=-6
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


def build_ai_resume(output_path: Path):
    """Builds Parth's Tier-1 AI / ML / GenAI Engineer Resume."""
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        leftMargin=26,
        rightMargin=26,
        topMargin=20,
        bottomMargin=18
    )
    
    s = create_styles()
    story = []

    # 1. Header
    story.append(Paragraph("PARTH MISHRA", s['name']))
    story.append(Spacer(1, 1))
    story.append(Paragraph("AI & Systems Engineer &bull; Python Backend & LLM Architecture", s['role']))
    story.append(Spacer(1, 1.5))
    contact_line = (
        'Bhopal, India (Open to Pan-India & Remote) &bull; +91-7985982208 &bull; '
        '<a href="mailto:parthmishra9942@gmail.com"><font color="#0284c7"><u>parthmishra9942@gmail.com</u></font></a> &bull; '
        '<a href="https://linkedin.com/in/parth-mishra-4b7578242"><font color="#0284c7"><u>linkedin.com/in/parth-mishra</u></font></a> &bull; '
        '<a href="https://github.com/parthmishra9942"><font color="#0284c7"><u>github.com/parthmishra9942</u></font></a> &bull; '
        '<a href="https://parthh.runs-on.dev"><font color="#0284c7"><u>parthh.runs-on.dev</u></font></a> &bull; '
        '<a href="https://leetcode.com/u/parth213g"><font color="#0284c7"><u>leetcode.com/u/parth213g</u></font></a>'
    )
    story.append(Paragraph(contact_line, s['contact']))
    story.append(Spacer(1, 1.5))
    story.append(HRFlowable(width="100%", thickness=0.8, color=s['rule_color'], spaceBefore=1, spaceAfter=2.0))

    # 2. Executive Summary
    story.append(Paragraph("SUMMARY", s['section']))
    summary_text = (
        "B.Tech CSE (AI/ML) candidate at VIT Bhopal (CGPA: 8.70) and <b>Oracle Certified in Agentic AI</b>. "
        "Engineered an in-memory vector database from first principles in Python (HNSW graph indexing, 38x faster than brute force) "
        "and production RAG pipelines grounded on local Ollama models. Experienced in building high-throughput FastAPI/Python backends, "
        "event-driven multi-agent systems, and streaming LLM integrations. 250+ LeetCode problems solved. Targeting AI Engineer & Backend SDE roles."
    )
    story.append(Paragraph(summary_text, s['body']))
    story.append(Spacer(1, 1.5))
    story.append(HRFlowable(width="100%", thickness=0.5, color=s['rule_color'], spaceBefore=1, spaceAfter=2.0))

    # 3. Technical Skills
    story.append(Paragraph("TECHNICAL SKILLS", s['section']))
    skills = [
        "<b>Languages:</b> Python (Proficient), C++, TypeScript, JavaScript (ES6+), SQL (PostgreSQL, MySQL), HTML5/CSS3",
        "<b>Generative AI & LLMs:</b> Agentic AI (LangGraph, MCP), RAG Architectures, Vector Search (HNSW, KD-Trees), Claude API, Groq, Ollama, Prompt Engineering, Semantic Embeddings, Structured Outputs",
        "<b>Backend & Systems:</b> FastAPI, Flask, Pydantic v2, RESTful APIs, Node.js, Express.js, Concurrency, Rate Limiting (SlowAPI), JWT Authentication, Row-Level Locking, Idempotency",
        "<b>DevOps & Infrastructure:</b> Docker, Docker Compose, Git/GitHub, Linux/Unix CLI, Postman, Vercel, Render, CI/CD Workflows",
        "<b>Core CS & Math:</b> Data Structures & Algorithms (250+ LeetCode), Linear Algebra, Probability & Statistics, PCA, Distributed Systems Principles"
    ]
    for sk in skills:
        story.append(Paragraph(f"&bull; {sk}", s['body']))
    story.append(Spacer(1, 1.5))
    story.append(HRFlowable(width="100%", thickness=0.5, color=s['rule_color'], spaceBefore=1, spaceAfter=2.0))

    # 4. Featured AI Projects
    story.append(Paragraph("FEATURED PROJECTS", s['section']))
    
    # Project 1: VectorDB
    story.append(Paragraph(
        '<b>VectorDB &mdash; In-Memory Vector Search Engine & RAG Pipeline</b> | <i>Python, Flask, NumPy, Ollama, HNSW</i> '
        '&bull; <a href="https://github.com/parthmishra9942/vectordb-python"><font color="#0284c7"><u>[GitHub]</u></font></a>',
        s['item_title']
    ))
    story.append(Paragraph("&bull; Architected an in-memory vector database from scratch in NumPy; implemented Hierarchical Navigable Small World (HNSW) graph indexing and KD-Trees with Cosine and Euclidean metrics.", s['bullet']))
    story.append(Paragraph("&bull; Slashed nearest-neighbor retrieval latency to <b>sub-15ms across 50,000+ 768-dimensional embeddings</b>, delivering a <b>38x throughput speedup</b> over baseline brute-force search.", s['bullet']))
    story.append(Paragraph("&bull; Built an end-to-end local RAG pipeline with document chunking, semantic search, Ollama (Llama 3.2) grounding, and interactive 2D PCA cluster visualization.", s['bullet']))
    story.append(Spacer(1, 1.2))

    # Project 2: Forge Autonomous Multi-Agent Engine
    story.append(Paragraph(
        '<b>Forge &mdash; Autonomous Multi-Agent Job Hunting & Telemetry System</b> | <i>Python, Playwright, SQLite, Anthropic Claude, FastAPI</i> '
        '&bull; <a href="https://github.com/parthmishra9942/PWP_jobhunt"><font color="#0284c7"><u>[GitHub]</u></font></a>',
        s['item_title']
    ))
    story.append(Paragraph("&bull; Engineered an autonomous 4-agent workflow (Scout, Evaluator, CV Adapter, Dispatcher) utilizing token-efficient zero-shot rule filtering, dropping 95%+ irrelevant jobs prior to model inference.", s['bullet']))
    story.append(Paragraph("&bull; Implemented dual-resume ATS semantic routing, automated form-filling via headless Playwright, and real-time IMAP telemetry logging 110+ applications into SQLite.", s['bullet']))
    story.append(Spacer(1, 1.2))

    # Project 3: AI Portfolio & Recruiter Assistant
    story.append(Paragraph(
        '<b>AI Portfolio & Interactive Recruiter Intelligence Agent</b> | <i>React, Vite, FastAPI, Groq API, SlowAPI</i> '
        '&bull; <a href="https://parthh.runs-on.dev"><font color="#0284c7"><u>[Live: parthh.runs-on.dev]</u></font></a> '
        '&bull; <a href="https://github.com/parthmishra9942/ai-portfolio"><font color="#0284c7"><u>[GitHub]</u></font></a>',
        s['item_title']
    ))
    story.append(Paragraph("&bull; Shipped high-concurrency streaming recruiter assistant on FastAPI and Groq API (openai/gpt-oss-20b), grounded on candidate project telemetry to prevent hallucinations.", s['bullet']))
    story.append(Paragraph("&bull; Implemented anti-abuse rate limits (20 req/min chat, 5 req/min JD matching) with SlowAPI; automated resume suitability scoring and skill gap analysis.", s['bullet']))
    story.append(Spacer(1, 1.2))

    # Project 4: AI Meal Tracker
    story.append(Paragraph(
        '<b>AI Meal Tracker & Vision Intelligence Engine</b> | <i>React, Vite, Claude API, Vision LLMs, Prompt Engineering</i> '
        '&bull; <a href="https://github.com/parthmishra9942/Ai-Meal-Tracker"><font color="#0284c7"><u>[GitHub]</u></font></a>',
        s['item_title']
    ))
    story.append(Paragraph("&bull; Developed an autonomous nutrition intelligence app converting free-text/image food descriptions into strictly structured JSON macronutrient breakdowns via Claude Vision API.", s['bullet']))
    story.append(Paragraph("&bull; Engineered domain-specific prompt priors encoding Indian regional culinary portion sizes, boosting macro accuracy over generic USDA reference databases.", s['bullet']))
    story.append(Spacer(1, 1.5))
    story.append(HRFlowable(width="100%", thickness=0.5, color=s['rule_color'], spaceBefore=1, spaceAfter=2.0))

    # 5. Experience
    story.append(Paragraph("EXPERIENCE", s['section']))
    story.append(Paragraph("<b>Software Engineering Intern (Front-End & Systems)</b> &mdash; Craftedge Academy | <i>Remote / Bhopal, India</i> &bull; <i>Oct 2025 &ndash; Apr 2026</i>", s['item_title']))
    story.append(Paragraph("&bull; Architected modular, responsive UI modules in React and JavaScript across client-facing academy platforms serving 1,000+ active learners with 100% QA pass rate.", s['bullet']))
    story.append(Paragraph("&bull; <b>Reduced initial page load latency by 28%</b> via component code-splitting, lazy-loading, and asset minification; eliminated mobile layout shifts.", s['bullet']))
    story.append(Paragraph("&bull; <b>Cut redundant network queries by 35%</b> without regressions by implementing centralized client-side state caching and debounced REST API hooks.", s['bullet']))
    story.append(Spacer(1, 1.5))
    story.append(HRFlowable(width="100%", thickness=0.5, color=s['rule_color'], spaceBefore=1, spaceAfter=2.0))

    # 6. Education
    story.append(Paragraph("EDUCATION", s['section']))
    edu_text = (
        "<b>Vellore Institute of Technology (VIT Bhopal)</b> &mdash; B.Tech in Computer Science & Engineering (AI/ML) &bull; <b>CGPA: 8.70 / 10.0</b> &bull; <i>2023 &ndash; 2027</i><br/>"
        "<i>Core Coursework: Data Structures & Algorithms, Machine Learning, Deep Learning, Natural Language Processing, DBMS, Operating Systems, Computer Networks</i>"
    )
    story.append(Paragraph(edu_text, s['body']))
    story.append(Spacer(1, 1.5))
    story.append(HRFlowable(width="100%", thickness=0.5, color=s['rule_color'], spaceBefore=1, spaceAfter=2.0))

    # 7. Certifications & Achievements
    story.append(Paragraph("CERTIFICATIONS & ACHIEVEMENTS", s['section']))
    certs = [
        '<b>Oracle Certified Foundations Associate &mdash; Agentic AI</b> (Oracle University, Sept 2026) &bull; <a href="https://catalog-education.oracle.com/pls/certview/sharebadge?id=139B1C4B805029402F7535640EC030111CB9054492D7F7A58B681DE8C377AC8C"><font color="#0284c7"><u>[Verify]</u></font></a> | Autonomous Agent Architectures & LLM Orchestration',
        '<b>CS50\'s Introduction to Artificial Intelligence with Python</b> (Harvard University, Oct 2026) &bull; <a href="https://certificates.cs50.io/3e7e245a-5d02-4e80-ac1f-375fd52c3581.pdf?size=letter"><font color="#0284c7"><u>[Verify]</u></font></a> | Minimax, Search Algorithms, Neural Networks & NLP',
        '<b>Applied Machine Learning in Python</b> (University of Michigan / Coursera, Jan 2026) &bull; <a href="https://www.coursera.org/account/accomplishments/verify/G1Q6ZYPKPWP4"><font color="#0284c7"><u>[Verify]</u></font></a> | Scikit-Learn Pipelines, Feature Engineering & Model Evaluation',
        '<b>Competitive Programming:</b> Solved <b>250+ algorithmic problems</b> across <a href="https://leetcode.com/u/parth213g"><font color="#0284c7"><u>LeetCode</u></font></a>, GFG, HackerRank (Dynamic Programming, Graph Theory, Trees, Two Pointers).',
        '<b>Academic Honors:</b> Ranked Top 3 in District Mathematics Olympiad (1,200+ candidates); Top 5 in State Mathematics Olympiad (7,000+ candidates).'
    ]
    for c in certs:
        story.append(Paragraph(f"&bull; {c}", s['body']))

    doc.build(story)


def build_fullstack_resume(output_path: Path):
    """Builds Parth's Tier-1 Full-Stack & SDE Systems Resume."""
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        leftMargin=26,
        rightMargin=26,
        topMargin=20,
        bottomMargin=18
    )
    
    s = create_styles()
    story = []

    # 1. Header
    story.append(Paragraph("PARTH MISHRA", s['name']))
    story.append(Spacer(1, 1))
    story.append(Paragraph("Full-Stack Developer &bull; TypeScript, React, Node.js & High-Throughput Python Backends", s['role']))
    story.append(Spacer(1, 1.5))
    contact_line = (
        'Bhopal, India (Open to Pan-India & Remote) &bull; +91-7985982208 &bull; '
        '<a href="mailto:parthmishra9942@gmail.com"><font color="#0284c7"><u>parthmishra9942@gmail.com</u></font></a> &bull; '
        '<a href="https://linkedin.com/in/parth-mishra-4b7578242"><font color="#0284c7"><u>linkedin.com/in/parth-mishra</u></font></a> &bull; '
        '<a href="https://github.com/parthmishra9942"><font color="#0284c7"><u>github.com/parthmishra9942</u></font></a> &bull; '
        '<a href="https://parthh.runs-on.dev"><font color="#0284c7"><u>parthh.runs-on.dev</u></font></a> &bull; '
        '<a href="https://leetcode.com/u/parth213g"><font color="#0284c7"><u>leetcode.com/u/parth213g</u></font></a>'
    )
    story.append(Paragraph(contact_line, s['contact']))
    story.append(Spacer(1, 1.5))
    story.append(HRFlowable(width="100%", thickness=0.8, color=s['rule_color'], spaceBefore=1, spaceAfter=2.0))

    # 2. Executive Summary
    story.append(Paragraph("SUMMARY", s['section']))
    summary_text = (
        "Full-Stack Developer and B.Tech CSE candidate at VIT Bhopal (CGPA: 8.70, 250+ LeetCode solved). "
        "Shipped end-to-end production web and mobile platforms with TypeScript, React, React Native, Node.js, and FastAPI. "
        "Experienced in architecting concurrency-safe booking services (pessimistic row locking, transactional outbox), "
        "license-key authorization engines with sub-80ms API response times, and event-driven automation architectures. Targeting Full-Stack & SDE Intern roles."
    )
    story.append(Paragraph(summary_text, s['body']))
    story.append(Spacer(1, 1.5))
    story.append(HRFlowable(width="100%", thickness=0.5, color=s['rule_color'], spaceBefore=1, spaceAfter=2.0))

    # 3. Technical Skills
    story.append(Paragraph("TECHNICAL SKILLS", s['section']))
    skills = [
        "<b>Frontend Development:</b> TypeScript, JavaScript (ES6+), React.js, React Native, Next.js, Vite, Tailwind CSS, HTML5, CSS3, Expo Router, Responsive UI, PWA",
        "<b>Backend & Systems:</b> Node.js, Express.js, FastAPI (Python 3.12), REST APIs, Asynchronous Programming, JWT Auth, Pydantic v2, SlowAPI Rate Limiting",
        "<b>Databases & Concurrency:</b> PostgreSQL 16, Supabase, MySQL, ACID Transactions, Row-Level Locking (SELECT FOR UPDATE), Idempotency Keys, Connection Pooling",
        "<b>DevOps & Architecture:</b> Docker, Docker Compose, Git, GitHub, pnpm Workspaces (Monorepo), Linux/Unix CLI, Postman, Vercel, Render",
        "<b>Testing & Engineering Rigor:</b> Pytest, Pytest-Asyncio (concurrency stress testing), Jest, Clean Architecture, CI/CD, 250+ LeetCode DSA Solutions"
    ]
    for sk in skills:
        story.append(Paragraph(f"&bull; {sk}", s['body']))
    story.append(Spacer(1, 1.5))
    story.append(HRFlowable(width="100%", thickness=0.5, color=s['rule_color'], spaceBefore=1, spaceAfter=2.0))

    # 4. Featured Full-Stack Projects
    story.append(Paragraph("FEATURED PROJECTS", s['section']))
    
    # Project 1: Insta Insights
    story.append(Paragraph(
        '<b>Insta Insights &mdash; License-Gated Mobile Analytics Platform</b> | <i>React Native, Expo, TypeScript, Node.js, PostgreSQL (Supabase), Render</i> '
        '&bull; <a href="https://github.com/parthmishra9942"><font color="#0284c7"><u>[GitHub]</u></font></a>',
        s['item_title']
    ))
    story.append(Paragraph("&bull; Architected full-stack mobile analytics application holding <b>API response latency sub-80ms</b> on production Render infrastructure.", s['bullet']))
    story.append(Paragraph("&bull; Built license-key authorization engine (generation, cryptographic validation, server-side revocation) with normalized PostgreSQL schemas and connection pooling.", s['bullet']))
    story.append(Paragraph("&bull; Structured client and Express server within a pnpm-workspaces monorepo sharing unified TypeScript type definitions; built custom data visualizers with react-native-svg.", s['bullet']))
    story.append(Spacer(1, 1.2))

    # Project 2: Eve Diagnostic Booking Service
    story.append(Paragraph(
        '<b>Eve Diagnostic Booking Service &mdash; High-Concurrency Booking Engine</b> | <i>FastAPI, PostgreSQL 16, Pydantic v2, Docker Compose, Pytest</i> '
        '&bull; <a href="https://github.com/parthmishra9942/eve-diagnostic-booking"><font color="#0284c7"><u>[GitHub]</u></font></a>',
        s['item_title']
    ))
    story.append(Paragraph("&bull; Eliminated double-booking race conditions under high concurrent traffic using <b>pessimistic row-level locking (SELECT ... FOR UPDATE)</b>.", s['bullet']))
    story.append(Paragraph("&bull; Guaranteed payment webhook idempotency via transactional outbox and unique idempotency keys, eliminating duplicate financial transactions and overbooking.", s['bullet']))
    story.append(Paragraph("&bull; Developed asynchronous Pytest concurrency test suites reproducing high-contention race conditions; containerized with multi-service Docker Compose.", s['bullet']))
    story.append(Spacer(1, 1.2))

    # Project 3: AI Portfolio Desktop Interface
    story.append(Paragraph(
        '<b>Interactive macOS Desktop Portfolio & Recruiter AI</b> | <i>React, Vite, Tailwind CSS, FastAPI, Groq Streaming API, Vercel</i> '
        '&bull; <a href="https://parthh.runs-on.dev"><font color="#0284c7"><u>[Live: parthh.runs-on.dev]</u></font></a> '
        '&bull; <a href="https://github.com/parthmishra9942/ai-portfolio"><font color="#0284c7"><u>[GitHub]</u></font></a>',
        s['item_title']
    ))
    story.append(Paragraph("&bull; Shipped a production macOS-themed desktop UI featuring draggable multi-window architecture, dock navigation, and live subdomain integration on runs-on.dev.", s['bullet']))
    story.append(Paragraph("&bull; Integrated streaming FastAPI LLM endpoint with token-bucket rate limiting (20 req/min chat, 5 req/min JD evaluation) and automated skill gap recommendations.", s['bullet']))
    story.append(Spacer(1, 1.2))

    # Project 4: VoiceCart
    story.append(Paragraph(
        '<b>VoiceCart &mdash; Offline-First Multilingual Voice Shopping PWA</b> | <i>JavaScript, Web Speech API, Service Workers, LocalStorage</i> '
        '&bull; <a href="https://github.com/parthmishra9942"><font color="#0284c7"><u>[GitHub]</u></font></a>',
        s['item_title']
    ))
    story.append(Paragraph("&bull; Built zero-backend offline-first PWA parsing voice input into itemized cart records across English, Spanish, French, and Hinglish with quantity/unit extraction.", s['bullet']))
    story.append(Paragraph("&bull; Implemented 3 client-side recommendation heuristics (frequent reorders, seasonal items, and substitutes) caching state via Service Workers and LocalStorage.", s['bullet']))
    story.append(Spacer(1, 1.5))
    story.append(HRFlowable(width="100%", thickness=0.5, color=s['rule_color'], spaceBefore=1, spaceAfter=2.0))

    # 5. Experience
    story.append(Paragraph("EXPERIENCE", s['section']))
    story.append(Paragraph("<b>Software Engineering Intern (Front-End & Systems)</b> &mdash; Craftedge Academy | <i>Remote / Bhopal, India</i> &bull; <i>Oct 2025 &ndash; Apr 2026</i>", s['item_title']))
    story.append(Paragraph("&bull; Architected modular, responsive UI modules in React and JavaScript across client-facing academy platforms serving 1,000+ active learners with 100% QA pass rate.", s['bullet']))
    story.append(Paragraph("&bull; <b>Reduced initial page load latency by 28%</b> via component code-splitting, lazy-loading, and asset minification; eliminated mobile layout shifts.", s['bullet']))
    story.append(Paragraph("&bull; <b>Cut redundant network queries by 35%</b> without regressions by implementing centralized client-side state caching and debounced REST API hooks.", s['bullet']))
    story.append(Spacer(1, 1.5))
    story.append(HRFlowable(width="100%", thickness=0.5, color=s['rule_color'], spaceBefore=1, spaceAfter=2.0))

    # 6. Education
    story.append(Paragraph("EDUCATION", s['section']))
    edu_text = (
        "<b>Vellore Institute of Technology (VIT Bhopal)</b> &mdash; B.Tech in Computer Science & Engineering (AI/ML) &bull; <b>CGPA: 8.70 / 10.0</b> &bull; <i>2023 &ndash; 2027</i><br/>"
        "<i>Core Coursework: Data Structures & Algorithms, Database Management Systems (DBMS), Operating Systems, Computer Networks, Software Engineering</i>"
    )
    story.append(Paragraph(edu_text, s['body']))
    story.append(Spacer(1, 1.5))
    story.append(HRFlowable(width="100%", thickness=0.5, color=s['rule_color'], spaceBefore=1, spaceAfter=2.0))

    # 7. Certifications & Achievements
    story.append(Paragraph("CERTIFICATIONS & ACHIEVEMENTS", s['section']))
    certs = [
        '<b>Oracle Certified Foundations Associate &mdash; Agentic AI</b> (Oracle University, Sept 2026) &bull; <a href="https://catalog-education.oracle.com/pls/certview/sharebadge?id=139B1C4B805029402F7535640EC030111CB9054492D7F7A58B681DE8C377AC8C"><font color="#0284c7"><u>[Verify]</u></font></a> | Autonomous Agent Workflows & System Orchestration',
        '<b>CS50\'s Introduction to Artificial Intelligence with Python</b> (Harvard University, Oct 2026) &bull; <a href="https://certificates.cs50.io/3e7e245a-5d02-4e80-ac1f-375fd52c3581.pdf?size=letter"><font color="#0284c7"><u>[Verify]</u></font></a> | Search Algorithms, Knowledge Systems & Logic',
        '<b>Applied Machine Learning in Python</b> (University of Michigan / Coursera, Jan 2026) &bull; <a href="https://www.coursera.org/account/accomplishments/verify/G1Q6ZYPKPWP4"><font color="#0284c7"><u>[Verify]</u></font></a> | Data Analysis, Feature Engineering & Model Evaluation',
        '<b>Competitive Programming:</b> Solved <b>250+ algorithmic problems</b> across <a href="https://leetcode.com/u/parth213g"><font color="#0284c7"><u>LeetCode</u></font></a>, GFG, HackerRank (Dynamic Programming, Graphs, Two Pointers).',
        '<b>Academic Honors:</b> Ranked Top 3 in District Mathematics Olympiad (1,200+ students); Top 5 in State Mathematics Olympiad (7,000+ students).'
    ]
    for c in certs:
        story.append(Paragraph(f"&bull; {c}", s['body']))

    doc.build(story)


def verify_resume(pdf_path: Path):
    reader = pypdf.PdfReader(str(pdf_path))
    num_pages = len(reader.pages)
    text = reader.pages[0].extract_text()
    
    # Verify hyperlinks
    links = []
    if '/Annots' in reader.pages[0]:
        for a in reader.pages[0]['/Annots']:
            obj = a.get_object()
            if '/A' in obj and '/URI' in obj['/A']:
                links.append(obj['/A']['/URI'])
                
    print(f"[{pdf_path.name}] Pages: {num_pages} | Words: {len(text.split())} | Size: {pdf_path.stat().st_size} bytes | Hyperlinks: {len(links)}")
    has_runs_on = any("parthh.runs-on.dev" in l for l in links)
    print(f"  -> Contains parthh.runs-on.dev hyperlink: {has_runs_on}")
    
    if num_pages != 1:
        print(f"  WARNING: {pdf_path.name} spilled over to {num_pages} pages! Adjust vertical spacing.")
        return False
    return True


if __name__ == "__main__":
    print("Building master resumes with ReportLab (Official Domain: parthh.runs-on.dev)...")
    
    ai_pdf = DOWNLOADS_DIR / "Parth_Mishra_Resume_AI.pdf"
    fs_pdf = DOWNLOADS_DIR / "Parth_Mishra_Resume_FullStack.pdf"
    gen_pdf = DOWNLOADS_DIR / "Parth_Mishra_RESUME.pdf"
    
    # 1. Build AI resume
    build_ai_resume(ai_pdf)
    verify_resume(ai_pdf)
    
    # 2. Build FullStack resume
    build_fullstack_resume(fs_pdf)
    verify_resume(fs_pdf)
    
    # 3. Parth_Mishra_RESUME.pdf defaults to AI resume
    shutil.copy2(ai_pdf, gen_pdf)
    
    # Also backup to documents/cv
    shutil.copy2(ai_pdf, CV_DIR / "Parth_Mishra_Resume_AI.pdf")
    shutil.copy2(fs_pdf, CV_DIR / "Parth_Mishra_Resume_FullStack.pdf")
    
    # Also copy to GitHub resume repository
    if RESUME_REPO_DIR.exists():
        shutil.copy2(ai_pdf, RESUME_REPO_DIR / "Parth_Mishra_Resume_AI.pdf")
        shutil.copy2(fs_pdf, RESUME_REPO_DIR / "Parth_Mishra_Resume_FullStack.pdf")
        print(f"Copied updated resumes to {RESUME_REPO_DIR}")

    print(f"\nSuccessfully compiled both resumes to {DOWNLOADS_DIR}, {CV_DIR}, and {RESUME_REPO_DIR}!")
