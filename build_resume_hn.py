from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

TTC = "/System/Library/Fonts/HelveticaNeue.ttc"
pdfmetrics.registerFont(TTFont("HN",        TTC, subfontIndex=0))
pdfmetrics.registerFont(TTFont("HN-Bold",   TTC, subfontIndex=1))
pdfmetrics.registerFont(TTFont("HN-It",     TTC, subfontIndex=2))
pdfmetrics.registerFont(TTFont("HN-BIt",    TTC, subfontIndex=3))
pdfmetrics.registerFont(TTFont("HN-Light",  TTC, subfontIndex=7))
pdfmetrics.registerFont(TTFont("HN-Medium", TTC, subfontIndex=10))
pdfmetrics.registerFont(TTFont("HN-MedIt",  TTC, subfontIndex=11))
pdfmetrics.registerFontFamily("HN", normal="HN", bold="HN-Bold", italic="HN-It", boldItalic="HN-BIt")
FA5 = "/opt/homebrew/lib/python3.14/site-packages/fontawesomefree/static/fontawesomefree/webfonts/"
pdfmetrics.registerFont(TTFont("FA5S", FA5 + "fa-solid-900.ttf"))
pdfmetrics.registerFont(TTFont("FA5B", FA5 + "fa-brands-400.ttf"))

PAGE_W, PAGE_H = letter
LM = RM = 0.45 * inch
BODY_W = PAGE_W - LM - RM

DARK = colors.HexColor("#1a1a1a")
GRAY = colors.HexColor("#444444")
RULE = colors.HexColor("#aaaaaa")

B  = 10        # body pt
BL = B * 1.15  # body leading (1.15 line spacing)

def st(name, font="HN", size=B, lead=BL, color=DARK,
       sb=0, sa=0, li=0, fi=0, align=None):
    kw = dict(fontName=font, fontSize=size, leading=lead, textColor=color,
              spaceBefore=sb, spaceAfter=sa, leftIndent=li, firstLineIndent=fi)
    if align is not None:
        kw["alignment"] = align
    return ParagraphStyle(name, **kw)

s_name  = st("name",  "HN-Bold",  22,  26,  sa=3,  align=TA_CENTER)
s_loc   = st("loc",   "HN",       10,  12,  sa=2,  align=TA_CENTER, color=GRAY)
s_cnt   = st("cnt",   "HN",       10,  12,  sa=0,  align=TA_CENTER, color=GRAY)
s_sec   = st("sec",   "HN-Bold",  13,  16,  sb=0,  sa=3)
# Fix 2: Company 12pt Bold, Role 11pt Medium-Italic — strict typographic contrast
s_org   = st("org",   "HN-Bold",  12,  BL,  sa=0)   # spaceBefore set on Table
s_orgr  = st("orgr",  "HN-Bold",  12,  BL,  sa=0,  align=TA_RIGHT)
s_role  = st("role",  "HN-MedIt", 11,  BL,  sb=0,  sa=0,  color=GRAY)
s_roler = st("roler", "HN-MedIt", 11,  BL,  sb=0,  sa=0,  color=GRAY, align=TA_RIGHT)
s_blt   = st("blt",   "HN",       B,   BL,  li=14, fi=-10, sa=1)
s_proj  = st("proj",  "HN",       10,  BL,  sb=5,  sa=0)
s_projr = st("projr", "HN-Bold",  10,  BL,  sb=5,  sa=0,  align=TA_RIGHT)
s_skl   = st("skl",   "HN-Bold",  B,   BL,  sa=2)
s_skv   = st("skv",   "HN",       B,   BL,  sa=2)

def hrule():
    return HRFlowable(width="100%", thickness=0.5, color=RULE, spaceAfter=3, spaceBefore=0)

SEC_GAP = 10  # uniform gap before every section header

def section(title):
    return [Spacer(1, SEC_GAP), Paragraph(title, s_sec), hrule()]

def row(left_p, right_p, lw_frac=0.60):
    lw = BODY_W * lw_frac
    rw = BODY_W - lw
    t = Table([[left_p, right_p]], colWidths=[lw, rw])
    t.hAlign = "LEFT"
    t.setStyle(TableStyle([
        ("ALIGN",         (1,0), (1,0), "RIGHT"),
        ("VALIGN",        (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING",   (0,0), (-1,-1), 0),
        ("RIGHTPADDING",  (0,0), (-1,-1), 0),
        ("TOPPADDING",    (0,0), (-1,-1), 0),
        ("BOTTOMPADDING", (0,0), (-1,-1), 0),
    ]))
    return t

def org_row(name, dates):
    # Fix 4: 8pt macro space before every company block
    t = row(Paragraph(name, s_org), Paragraph(dates, s_orgr))
    t.spaceBefore = 5
    t.spaceAfter = 3
    return t

def role_row(role, loc):
    # Fix 1 continued: clear gap between role line and first bullet
    t = row(Paragraph(role, s_role), Paragraph(loc, s_roler))
    t.spaceAfter = 4
    return t

def proj_row(name, tech, date, url=None):
    linked = f'<a href="{url}" color="#1a1a1a"><b>{name}</b></a>' if url else f'<b>{name}</b>'
    left = f'{linked}<font name="HN-It" color="#555555"> | {tech}</font>'
    t = row(Paragraph(left, s_proj), Paragraph(date, s_projr), lw_frac=0.68)
    t.spaceAfter = 4
    return t

def blt(text):
    return Paragraph(f"\u2022\u2002{text}", s_blt)

def skill(label, value):
    t = Table([[Paragraph(label, s_skl), Paragraph(value, s_skv)]],
              colWidths=[BODY_W * 0.24, BODY_W * 0.76])
    t.hAlign = "LEFT"
    t.setStyle(TableStyle([
        ("VALIGN",        (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING",   (0,0), (-1,-1), 0),
        ("RIGHTPADDING",  (0,0), (-1,-1), 0),
        ("TOPPADDING",    (0,0), (-1,-1), 1),
        ("BOTTOMPADDING", (0,0), (-1,-1), 1),
    ]))
    return t

doc = SimpleDocTemplate(
    "/Users/npvivek/Projects/resume/Vivek-Resume-HN.pdf",
    pagesize=letter,
    leftMargin=LM, rightMargin=RM,
    topMargin=0.40*inch, bottomMargin=0.40*inch,
    title="Vivek Nakka — Resume",
)

story = []

story += [
    Paragraph("VIVEK NAKKA", s_name),
    Paragraph("Bangalore, India", s_loc),
    Paragraph(
        '<font name="FA5S" size="9">\uf095</font>'
        ' <a href="tel:+918179986536" color="#1a1a1a">+91-8179986536</a>'
        ' &nbsp;&nbsp;\u2022&nbsp;&nbsp; '
        '<font name="FA5S" size="9">\uf0e0</font>'
        ' <a href="mailto:npvivek01@gmail.com" color="#1a1a1a">npvivek01@gmail.com</a>'
        ' &nbsp;&nbsp;\u2022&nbsp;&nbsp; '
        '<font name="FA5B" size="9">\uf0e1</font>'
        ' <a href="https://linkedin.com/in/npvivek" color="#1a1a1a">npvivek</a>'
        ' &nbsp;&nbsp;\u2022&nbsp;&nbsp; '
        '<font name="FA5B" size="9">\uf09b</font>'
        ' <a href="https://github.com/Npvivek" color="#1a1a1a">Npvivek</a>',
        s_cnt),
    Spacer(1, 5),
]

# Fix 1: Experience first — strongest signal at top
story += section("Experience")

story += [org_row("JPMorganChase", "Dec 2024 \u2013 Present"),
          role_row("Applied AI/ML Engineer", "Bangalore, India")]
story += [
    blt("Building a multi-agent AI system for CIB Markets Engineering & Architecture to decompose a legacy monolithic pricing platform (20+ service boundaries) into a modern component-based architecture."),
    blt("Designing LLM-driven agentic workflows that parse and analyze legacy codebases, auto-generating target-state service components to eliminate manual rewrite overhead across the migration."),
    blt("Embedding LLM automation into a mission-critical modernization program serving CIB Markets pricing infrastructure across multiple asset classes and trading desks."),
]

story += [org_row("ContinuServe", "June 2024 \u2013 Dec 2024"),
          role_row("AI/ML Engineer", "Bangalore, India")]
story += [
    blt("Architected a multimodal document classification pipeline using API-based LLMs and advanced prompt engineering, achieving 95%+ accuracy in production."),
    # Fix 5: Specific parameter stat, remove "minimal" vagueness
    blt("Fine-tuned Qwen2-VL with LoRA adapters (PEFT), freezing 98%+ of base parameters while improving classification performance by 30% — delivering accuracy gains at a fraction of full fine-tune compute."),
    # Fix 5: Add time metric to analytics bullet
    blt("Built LangGraph/CrewAI agentic workflows that autonomously explore structured datasets and auto-generate analytics-ready Python scripts, cutting ad-hoc reporting turnaround from days to under an hour."),
    # Fix 5: Add deployment scope
    blt("Shipped Dockerized Flask/FastAPI microservices for SharePoint automation and DL pipeline orchestration, deployed to cloud and serving concurrent internal team workflows in production."),
]

story += [org_row("Neetprep Gooded Technologies", "Sep 2022 \u2013 Dec 2022"),
          role_row("Software Development Engineer Intern", "New Delhi, India")]
story += [
    blt("Engineered a course-delivery frontend (HTML/CSS/JS) against a Ruby on Rails MVC backend, shipping features iteratively across two-week agile sprint cycles."),
]

story += section("Projects")
story += [
    # Fix 6: Rename projects; Fix 7: Reframe as engineering constraint solved
    proj_row("Internal Policy Retrieval Engine", "Python, LangChain, FAISS, HuggingFace, GroQ", "Sep 2024", url="https://github.com/Npvivek/PDF-QA-Chatbot"),
    blt("Engineered a low-latency semantic retrieval system over internal policy documents; applied FAISS vector indexing with HuggingFace embeddings and constrained GroQ inference to enforce strict retrieval boundaries, eliminating hallucinated out-of-scope responses."),
    Spacer(1, 6),
    proj_row("Anime Recommender System", "Python, LangChain, ChromaDB", "Aug 2024", url="https://github.com/Npvivek/Anime-Recommender"),
    blt("Eliminated keyword-matching brittleness by fine-tuning SentenceTransformers on domain-specific synopses and routing queries through a ChromaDB-backed RetrievalQA chain, enabling nuanced multi-turn preference resolution over a corpus of 10k+ titles."),
]

# Fix 1: Education moves below experience
story += section("Education")
story += [
    org_row("Jawaharlal Nehru University", "2018 \u2013 2023"),
    role_row("Integrated Dual Degree (B.Tech + M.Tech) in Computer Science", "Delhi, India"),
]

story += section("Technical Skills")
story += [
    skill("Languages",                "Python, JavaScript (ES6), C/C++, SQL"),
    skill("AI/ML",                    "LangChain, LangGraph, PyTorch, TensorFlow, Keras, Scikit-Learn, HuggingFace"),
    skill("Backend",                  "Flask, FastAPI, Node.js/Express, Ruby on Rails"),
    skill("Databases",                "PostgreSQL, MySQL, FAISS, ChromaDB, AstraDB"),
    skill("Cloud & DevOps",           "Docker, Linux, Git/GitHub, Microsoft Graph API"),
    skill("Tools",                    "Postman, Microsoft Copilot Studio, n8n"),
]

doc.build(story)
print("Done \u2192 /Users/npvivek/Projects/resume/Vivek-Resume-HN.pdf")
