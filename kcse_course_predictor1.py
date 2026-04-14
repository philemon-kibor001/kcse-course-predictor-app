import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from dataclasses import dataclass
from typing import List, Dict, Optional

# ─── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="KCSE Course Predictor",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;600;700&family=Syne:wght@700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Space Grotesk', sans-serif;
}

h1, h2, h3 {
    font-family: 'Syne', sans-serif;
}

/* Main background */
.main {
    background: linear-gradient(135deg, #0a0e1a 0%, #0d1b2a 50%, #0a1628 100%);
    min-height: 100vh;
}

/* Hero header */
.hero-header {
    background: linear-gradient(135deg, #1a2a4a 0%, #0d2137 100%);
    border: 1px solid rgba(59, 130, 246, 0.3);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}

.hero-header::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -10%;
    width: 300px;
    height: 300px;
    background: radial-gradient(circle, rgba(59,130,246,0.15) 0%, transparent 70%);
    pointer-events: none;
}

.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: 2.4rem;
    font-weight: 800;
    background: linear-gradient(90deg, #60a5fa, #a78bfa, #34d399);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0 0 0.5rem 0;
}

.hero-sub {
    color: #94a3b8;
    font-size: 1.05rem;
    margin: 0;
}

/* Grade card */
.grade-pill {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 99px;
    font-weight: 700;
    font-size: 0.85rem;
    letter-spacing: 0.05em;
}

/* Course card */
.course-card {
    background: linear-gradient(135deg, #1e293b, #1a2540);
    border: 1px solid rgba(99, 102, 241, 0.25);
    border-radius: 14px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1rem;
    transition: all 0.3s ease;
}

.course-card:hover {
    border-color: rgba(99, 102, 241, 0.6);
    transform: translateY(-2px);
    box-shadow: 0 8px 30px rgba(99, 102, 241, 0.15);
}

.course-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.1rem;
    font-weight: 700;
    color: #e2e8f0;
    margin-bottom: 0.3rem;
}

.course-uni {
    color: #94a3b8;
    font-size: 0.85rem;
    margin-bottom: 0.5rem;
}

.match-badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 99px;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.04em;
}

.match-excellent { background: rgba(52,211,153,0.15); color: #34d399; border: 1px solid rgba(52,211,153,0.3); }
.match-good      { background: rgba(251,191, 36,0.15); color: #fbbf24; border: 1px solid rgba(251,191,36,0.3); }
.match-fair      { background: rgba(249,115, 22,0.15); color: #f97316; border: 1px solid rgba(249,115,22,0.3); }
.match-low       { background: rgba(239, 68, 68,0.15); color: #ef4444; border: 1px solid rgba(239,68,68,0.3); }

/* Metric box */
.metric-box {
    background: linear-gradient(135deg, #1e293b, #162035);
    border: 1px solid rgba(148, 163, 184, 0.15);
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    text-align: center;
}

.metric-value {
    font-family: 'Syne', sans-serif;
    font-size: 2rem;
    font-weight: 800;
    color: #60a5fa;
}

.metric-label {
    color: #64748b;
    font-size: 0.82rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-top: 0.2rem;
}

/* Section titles */
.section-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.3rem;
    font-weight: 700;
    color: #e2e8f0;
    border-left: 3px solid #6366f1;
    padding-left: 0.8rem;
    margin: 1.5rem 0 1rem 0;
}

/* Sidebar styling */
section[data-testid="stSidebar"] {
    background: #0d1b2a;
    border-right: 1px solid rgba(255,255,255,0.07);
}

/* Divider */
hr { border-color: rgba(255,255,255,0.07) !important; }

/* Warning/info boxes */
.info-box {
    background: rgba(59,130,246,0.1);
    border: 1px solid rgba(59,130,246,0.3);
    border-radius: 10px;
    padding: 0.9rem 1.2rem;
    color: #93c5fd;
    font-size: 0.9rem;
    margin: 0.8rem 0;
}
</style>
""", unsafe_allow_html=True)


# ─── Data ───────────────────────────────────────────────────────────────────────

GRADE_POINTS = {
    "A": 12, "A-": 11,
    "B+": 10, "B": 9, "B-": 8,
    "C+": 7, "C": 6, "C-": 5,
    "D+": 4, "D": 3, "D-": 2,
    "E": 1
}

GRADE_OPTIONS = list(GRADE_POINTS.keys())

SUBJECTS = {
    "Mathematics": "core",
    "English": "core",
    "Kiswahili": "core",
    "Biology": "science",
    "Chemistry": "science",
    "Physics": "science",
    "History & Government": "humanities",
    "Geography": "humanities",
    "Christian Religious Education": "humanities",
    "Islamic Religious Education": "humanities",
    "Home Science": "technical",
    "Agriculture": "technical",
    "Business Studies": "business",
    "Computer Studies": "technical",
    "Art & Design": "creative",
    "Music": "creative",
    "French": "language",
    "German": "language",
    "Arabic": "language",
}

@dataclass
class Course:
    name: str
    faculty: str
    universities: List[str]
    min_points: int          # minimum mean grade points
    required_subjects: Dict[str, int]   # subject -> min grade points
    preferred_subjects: List[str]
    description: str
    duration: str
    career_paths: List[str]

COURSES = [
    Course("Bachelor of Medicine & Surgery (MBChB)", "Health Sciences",
           ["University of Nairobi", "Moi University", "JKUAT", "Mount Kenya University"],
           10,  # B+ mean
           {"Biology": 10, "Chemistry": 10, "Mathematics": 8, "Physics": 8, "English": 8},
           ["Biology", "Chemistry", "Physics"],
           "Study human health, disease diagnosis, and treatment. One of Kenya's most prestigious courses.",
           "6 years", ["Medical Doctor", "Specialist Surgeon", "Researcher", "Public Health Officer"]),

    Course("Bachelor of Pharmacy", "Health Sciences",
           ["University of Nairobi", "Kenyatta University", "JKUAT"],
           9,
           {"Biology": 9, "Chemistry": 10, "Mathematics": 7, "English": 7},
           ["Chemistry", "Biology"],
           "Focus on drug development, dispensing, and patient care.",
           "5 years", ["Pharmacist", "Clinical Researcher", "Drug Regulatory Officer"]),

    Course("Bachelor of Nursing", "Health Sciences",
           ["KMTC", "Kenyatta University", "Mount Kenya University", "JKUAT"],
           7,
           {"Biology": 8, "Chemistry": 7, "English": 7},
           ["Biology", "Chemistry"],
           "Care for patients and communities across all health settings.",
           "4 years", ["Registered Nurse", "Midwife", "Community Health Officer"]),

    Course("Bachelor of Engineering (Civil)", "Engineering",
           ["University of Nairobi", "JKUAT", "Moi University", "Dedan Kimathi University"],
           9,
           {"Mathematics": 10, "Physics": 9, "Chemistry": 8, "English": 7},
           ["Mathematics", "Physics", "Chemistry"],
           "Design roads, bridges, dams, and infrastructure across Kenya and Africa.",
           "5 years", ["Civil Engineer", "Structural Engineer", "Project Manager", "Urban Planner"]),

    Course("Bachelor of Engineering (Electrical)", "Engineering",
           ["University of Nairobi", "JKUAT", "Dedan Kimathi University"],
           9,
           {"Mathematics": 10, "Physics": 10, "Chemistry": 7},
           ["Mathematics", "Physics"],
           "Power systems, electronics, telecommunications, and renewable energy.",
           "5 years", ["Electrical Engineer", "Power Systems Analyst", "Telecom Engineer"]),

    Course("Bachelor of Science (Computer Science)", "ICT",
           ["University of Nairobi", "Strathmore", "JKUAT", "Kenyatta University"],
           8,
           {"Mathematics": 9, "Physics": 7, "English": 7},
           ["Mathematics", "Computer Studies"],
           "Software development, AI, data science, and systems design.",
           "4 years", ["Software Developer", "Data Scientist", "AI Engineer", "CTO"]),

    Course("Bachelor of Science (Information Technology)", "ICT",
           ["Strathmore University", "USIU-Africa", "KCA University", "Zetech University"],
           7,
           {"Mathematics": 7, "English": 7},
           ["Mathematics", "Computer Studies"],
           "Practical ICT skills for business and enterprise systems.",
           "4 years", ["IT Manager", "Systems Analyst", "Network Admin", "Database Admin"]),

    Course("Bachelor of Commerce (Accounting)", "Business",
           ["University of Nairobi", "KCA University", "Kenyatta University", "Strathmore"],
           7,
           {"Mathematics": 7, "Business Studies": 7, "English": 8},
           ["Mathematics", "Business Studies"],
           "Financial reporting, auditing, taxation, and corporate finance.",
           "4 years", ["Accountant", "Auditor", "CPA", "CFO", "Tax Consultant"]),

    Course("Bachelor of Economics", "Business",
           ["University of Nairobi", "Kenyatta University", "Egerton University"],
           8,
           {"Mathematics": 9, "English": 8},
           ["Mathematics", "Business Studies", "Geography"],
           "Economic policy, development economics, and financial markets.",
           "4 years", ["Economist", "Policy Analyst", "Investment Banker", "Research Fellow"]),

    Course("Bachelor of Laws (LLB)", "Law",
           ["University of Nairobi", "Strathmore", "Moi University", "USIU-Africa"],
           9,
           {"English": 10, "History & Government": 9},
           ["English", "History & Government", "Kiswahili"],
           "Constitutional, commercial, criminal, and international law.",
           "4 years + pupilage", ["Advocate", "State Counsel", "Judge", "Legal Consultant"]),

    Course("Bachelor of Education (Science)", "Education",
           ["Kenyatta University", "Moi University", "Egerton University"],
           7,
           {"Biology": 7, "Chemistry": 7, "Mathematics": 7, "English": 7},
           ["Biology", "Chemistry", "Physics", "Mathematics"],
           "Train as a secondary school science teacher.",
           "4 years", ["Secondary Teacher", "Education Officer", "Curriculum Developer"]),

    Course("Bachelor of Education (Arts)", "Education",
           ["Kenyatta University", "Moi University", "Maseno University"],
           6,
           {"English": 7, "History & Government": 7},
           ["English", "History & Government", "Kiswahili"],
           "Train as a humanities, languages, or social studies teacher.",
           "4 years", ["Secondary Teacher", "Education Officer", "School Administrator"]),

    Course("Bachelor of Agriculture", "Agriculture",
           ["University of Nairobi", "Egerton University", "Moi University"],
           6,
           {"Biology": 7, "Chemistry": 7, "Agriculture": 7, "Mathematics": 6},
           ["Biology", "Chemistry", "Agriculture"],
           "Crop science, livestock, soil science, and agribusiness.",
           "4 years", ["Agronomist", "Farm Manager", "Food Scientist", "Agricultural Officer"]),

    Course("Bachelor of Veterinary Medicine", "Health Sciences",
           ["University of Nairobi"],
           9,
           {"Biology": 10, "Chemistry": 9, "Physics": 8, "Mathematics": 8},
           ["Biology", "Chemistry"],
           "Animal health, surgery, public health, and wildlife medicine.",
           "5 years", ["Veterinary Surgeon", "Wildlife Officer", "Animal Health Inspector"]),

    Course("Bachelor of Architecture", "Built Environment",
           ["University of Nairobi", "Technical University of Kenya"],
           8,
           {"Mathematics": 9, "Physics": 8, "Art & Design": 9, "English": 7},
           ["Mathematics", "Art & Design", "Physics"],
           "Architectural design, urban planning, and built environment.",
           "5 years", ["Architect", "Urban Planner", "Interior Designer"]),

    Course("Bachelor of Environmental Science", "Environmental",
           ["University of Nairobi", "Kenyatta University", "Egerton University"],
           7,
           {"Biology": 7, "Chemistry": 7, "Geography": 7},
           ["Biology", "Chemistry", "Geography"],
           "Environmental management, conservation, and climate change adaptation.",
           "4 years", ["Environmental Officer", "Climate Analyst", "Conservation Manager"]),

    Course("Bachelor of Journalism & Mass Communication", "Media",
           ["University of Nairobi", "Daystar University", "USIU-Africa"],
           6,
           {"English": 8, "Kiswahili": 7},
           ["English", "History & Government"],
           "Media production, reporting, digital journalism, and communications.",
           "4 years", ["Journalist", "Media Producer", "PR Officer", "Content Creator"]),

    Course("Bachelor of Hospitality Management", "Tourism",
           ["Kenyatta University", "Moi University", "Kenya Utalii College"],
           5,
           {"English": 6, "Home Science": 6},
           ["Home Science", "Business Studies"],
           "Hotel management, tourism, catering, and event planning.",
           "4 years", ["Hotel Manager", "Tour Operator", "Event Planner", "Chef Manager"]),

    Course("Bachelor of Social Work", "Social Sciences",
           ["University of Nairobi", "Kenyatta University", "Catholic University"],
           5,
           {"English": 7},
           ["History & Government", "Christian Religious Education"],
           "Community development, counseling, and social welfare programs.",
           "4 years", ["Social Worker", "NGO Officer", "Community Developer", "Counselor"]),

    Course("Bachelor of Actuarial Science", "Business",
           ["University of Nairobi", "Kenyatta University", "Strathmore"],
           10,
           {"Mathematics": 11, "English": 8},
           ["Mathematics", "Business Studies"],
           "Risk modeling, insurance mathematics, and financial risk management.",
           "4 years", ["Actuary", "Risk Analyst", "Insurance Manager", "Pension Fund Manager"]),
]

FACULTY_COLORS = {
    "Health Sciences": "#34d399",
    "Engineering": "#60a5fa",
    "ICT": "#a78bfa",
    "Business": "#fbbf24",
    "Law": "#f97316",
    "Education": "#f472b6",
    "Agriculture": "#86efac",
    "Built Environment": "#fb923c",
    "Environmental": "#4ade80",
    "Media": "#e879f9",
    "Social Sciences": "#38bdf8",
}


# ─── Helper Functions ────────────────────────────────────────────────────────────

def grade_points(grade: str) -> int:
    return GRADE_POINTS.get(grade, 0)

def compute_mean_points(grades: Dict[str, str]) -> float:
    pts = [grade_points(g) for g in grades.values() if g]
    return sum(pts) / len(pts) if pts else 0

def mean_to_grade(points: float) -> str:
    for grade, pt in GRADE_POINTS.items():
        if points >= pt:
            return grade
    return "E"

def match_score(course: Course, grades: Dict[str, str], mean: float) -> Optional[float]:
    """Returns 0-100 match score, or None if hard requirement not met."""
    if mean < course.min_points:
        return None

    score = 100.0
    subject_scores = []

    for subj, min_pt in course.required_subjects.items():
        student_pt = grade_points(grades.get(subj, "E"))
        if student_pt < min_pt:
            return None  # Hard fail
        gap = student_pt - min_pt
        subject_scores.append(min(gap * 8, 40))

    # Mean bonus
    mean_bonus = min((mean - course.min_points) * 5, 30)

    # Preferred subjects bonus
    pref_bonus = 0
    for subj in course.preferred_subjects:
        pt = grade_points(grades.get(subj, "E"))
        if pt >= 7:
            pref_bonus += 5
    pref_bonus = min(pref_bonus, 20)

    avg_subj = (sum(subject_scores) / max(len(subject_scores), 1))
    final = min(40 + avg_subj * 0.5 + mean_bonus + pref_bonus, 100)
    return round(final, 1)

def get_match_label(score: float) -> tuple:
    if score >= 80:
        return "Excellent Match", "match-excellent"
    elif score >= 65:
        return "Good Match", "match-good"
    elif score >= 50:
        return "Fair Match", "match-fair"
    else:
        return "Possible", "match-low"

def get_mean_color(pts: float) -> str:
    if pts >= 10: return "#34d399"
    elif pts >= 8: return "#60a5fa"
    elif pts >= 6: return "#fbbf24"
    elif pts >= 4: return "#f97316"
    return "#ef4444"


# ─── UI ─────────────────────────────────────────────────────────────────────────

# Hero
st.markdown("""
<div class="hero-header">
  <div class="hero-title">🎓 KCSE Course Predictor</div>
  <p class="hero-sub">Enter your KCSE subject grades to discover university courses you qualify for across Kenya</p>
</div>
""", unsafe_allow_html=True)

# ── Sidebar: Grade Input ─────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 📝 Enter Your KCSE Grades")
    st.markdown("<small style='color:#64748b'>Select grades for subjects you sat</small>", unsafe_allow_html=True)
    st.divider()

    grades = {}
    core_subjects = [s for s, t in SUBJECTS.items() if t == "core"]
    other_subjects = [s for s, t in SUBJECTS.items() if t != "core"]

    st.markdown("**Compulsory Subjects**")
    for subj in core_subjects:
        g = st.selectbox(subj, ["—"] + GRADE_OPTIONS, key=f"grade_{subj}")
        if g != "—":
            grades[subj] = g

    st.markdown("**Optional Subjects**")
    for subj in other_subjects:
        g = st.selectbox(subj, ["—"] + GRADE_OPTIONS, key=f"grade_{subj}")
        if g != "—":
            grades[subj] = g

    st.divider()
    st.markdown("**🔍 Filter Results**")
    faculty_filter = st.multiselect(
        "Faculty / Field",
        options=sorted(set(c.faculty for c in COURSES)),
        default=[]
    )
    min_match = st.slider("Minimum Match Score", 0, 100, 40, 5)
    predict_btn = st.button("🔮 Predict My Courses", use_container_width=True, type="primary")


# ── Main Content ─────────────────────────────────────────────────────────────────

if not grades:
    st.markdown("""
    <div class="info-box">
    👈 <strong>Get started:</strong> Enter your KCSE subject grades in the sidebar, then click <em>Predict My Courses</em>.
    </div>
    """, unsafe_allow_html=True)

    # Sample guidance
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div class="metric-box">
        <div class="metric-value">47</div>
        <div class="metric-label">Counties Supported</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="metric-box">
        <div class="metric-value">20+</div>
        <div class="metric-label">Courses Analyzed</div>
        </div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class="metric-box">
        <div class="metric-value">30+</div>
        <div class="metric-label">Universities Listed</div>
        </div>""", unsafe_allow_html=True)

    st.divider()
    st.markdown("### How it Works")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("#### 1️⃣ Enter Grades\nAdd your KCSE results subject by subject in the sidebar.")
    with c2:
        st.markdown("#### 2️⃣ Analyse\nThe system checks subject requirements and your overall mean against each course's cutoff.")
    with c3:
        st.markdown("#### 3️⃣ Discover\nGet ranked course matches with match scores, universities, and career paths.")

else:
    mean_pts = compute_mean_points(grades)
    mean_grade = mean_to_grade(mean_pts)
    mean_color = get_mean_color(mean_pts)

    # ── Summary Metrics ────────────────────────────────────────────────────────
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="metric-box">
        <div class="metric-value" style="color:{mean_color}">{mean_grade}</div>
        <div class="metric-label">Mean Grade</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-box">
        <div class="metric-value" style="color:{mean_color}">{mean_pts:.1f}</div>
        <div class="metric-label">Mean Points</div>
        </div>""", unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="metric-box">
        <div class="metric-value">{len(grades)}</div>
        <div class="metric-label">Subjects Entered</div>
        </div>""", unsafe_allow_html=True)

    # Compute matches
    results = []
    for course in COURSES:
        sc = match_score(course, grades, mean_pts)
        if sc is not None and sc >= min_match:
            if not faculty_filter or course.faculty in faculty_filter:
                results.append((course, sc))
    results.sort(key=lambda x: x[1], reverse=True)

    with col4:
        st.markdown(f"""
        <div class="metric-box">
        <div class="metric-value" style="color:#34d399">{len(results)}</div>
        <div class="metric-label">Courses Matched</div>
        </div>""", unsafe_allow_html=True)

    # ── Grade Profile Chart ────────────────────────────────────────────────────
    st.markdown('<div class="section-title">📊 Your Subject Profile</div>', unsafe_allow_html=True)

    subj_list = list(grades.keys())
    pts_list = [grade_points(grades[s]) for s in subj_list]
    colors_bar = [get_mean_color(p) for p in pts_list]

    fig = go.Figure(go.Bar(
        x=subj_list, y=pts_list,
        marker_color=colors_bar,
        text=[grades[s] for s in subj_list],
        textposition='outside',
        textfont=dict(color='white', size=13, family='Space Grotesk'),
    ))
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#94a3b8', family='Space Grotesk'),
        xaxis=dict(gridcolor='rgba(255,255,255,0.05)', tickangle=-30),
        yaxis=dict(gridcolor='rgba(255,255,255,0.05)', range=[0, 13], tickvals=list(range(1, 13)),
                   ticktext=list(GRADE_POINTS.keys())),
        margin=dict(t=20, b=10, l=10, r=10),
        height=280,
        showlegend=False,
    )
    st.plotly_chart(fig, use_container_width=True)

    # ── Course Results ─────────────────────────────────────────────────────────
    if not results:
        st.warning("⚠️ No courses matched your current grades and filters. Try lowering the minimum match score or adding more subject grades.")
    else:
        st.markdown(f'<div class="section-title">🎯 Matched Courses ({len(results)} found)</div>', unsafe_allow_html=True)

        # Distribution chart
        faculties = {}
        for c, sc in results:
            faculties[c.faculty] = faculties.get(c.faculty, 0) + 1

        fig2 = go.Figure(go.Pie(
            labels=list(faculties.keys()),
            values=list(faculties.values()),
            hole=0.55,
            marker=dict(colors=[FACULTY_COLORS.get(f, "#6366f1") for f in faculties.keys()]),
            textinfo='label+percent',
            textfont=dict(size=11, family='Space Grotesk'),
        ))
        fig2.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#94a3b8'),
            margin=dict(t=10, b=10, l=10, r=10),
            height=240,
            showlegend=False,
        )

        c_chart, c_top = st.columns([1, 2])
        with c_chart:
            st.plotly_chart(fig2, use_container_width=True)
        with c_top:
            st.markdown("**Top Matches**")
            for course, sc in results[:4]:
                label, badge = get_match_label(sc)
                fc = FACULTY_COLORS.get(course.faculty, "#6366f1")
                st.markdown(f"""
                <div style="display:flex; align-items:center; gap:10px; padding:8px 0; border-bottom:1px solid rgba(255,255,255,0.06)">
                  <span style="font-size:1.4rem; min-width:2.5rem; text-align:center; background:rgba(255,255,255,0.05); border-radius:8px; padding:4px">🎓</span>
                  <div style="flex:1">
                    <div style="color:#e2e8f0; font-weight:600; font-size:0.92rem">{course.name}</div>
                    <div style="color:#64748b; font-size:0.78rem">{course.faculty} · {course.duration}</div>
                  </div>
                  <div>
                    <span style="background:rgba(99,102,241,0.15); color:#a5b4fc; border:1px solid rgba(99,102,241,0.3); border-radius:99px; padding:3px 10px; font-size:0.8rem; font-weight:700">{sc:.0f}%</span>
                  </div>
                </div>""", unsafe_allow_html=True)

        st.divider()

        # Detailed cards
        for i, (course, sc) in enumerate(results):
            label, badge = get_match_label(sc)
            fc = FACULTY_COLORS.get(course.faculty, "#6366f1")
            unis = " · ".join(course.universities[:3])
            careers = ", ".join(course.career_paths[:3])

            with st.expander(f"{'⭐ ' if sc >= 80 else ''}**{course.name}** — {sc:.0f}% match  ·  {course.faculty}", expanded=(i < 3)):
                c1, c2 = st.columns([3, 1])
                with c1:
                    st.markdown(f"**📖 About:** {course.description}")
                    st.markdown(f"**🏫 Universities:** {unis}")
                    st.markdown(f"**⏱️ Duration:** {course.duration}")
                    st.markdown(f"**💼 Careers:** {careers}")

                    # Subject requirements
                    req_rows = []
                    for subj, min_pt in course.required_subjects.items():
                        student_pt = grade_points(grades.get(subj, "E"))
                        student_grade = grades.get(subj, "Not sat")
                        req_grade = [g for g, p in GRADE_POINTS.items() if p == min_pt][0]
                        status = "✅" if student_pt >= min_pt else "❌"
                        req_rows.append({
                            "Subject": subj,
                            "Required": req_grade,
                            "Your Grade": student_grade,
                            "Status": status
                        })
                    if req_rows:
                        st.markdown("**📋 Subject Requirements:**")
                        df = pd.DataFrame(req_rows)
                        st.dataframe(df, hide_index=True, use_container_width=True,
                                     column_config={
                                         "Status": st.column_config.TextColumn(width="small"),
                                         "Required": st.column_config.TextColumn(width="small"),
                                         "Your Grade": st.column_config.TextColumn(width="small"),
                                     })
                with c2:
                    st.markdown(f"""
                    <div style="text-align:center; padding:1.5rem; background:rgba(255,255,255,0.04); border-radius:12px; border:1px solid rgba(255,255,255,0.08)">
                      <div style="font-size:2.8rem; font-weight:800; color:{fc}; font-family:'Syne',sans-serif">{sc:.0f}<span style="font-size:1.2rem">%</span></div>
                      <div style="color:#64748b; font-size:0.78rem; text-transform:uppercase; letter-spacing:0.08em; margin-top:4px">Match Score</div>
                      <br>
                      <span class="match-badge {badge}">{label}</span>
                    </div>""", unsafe_allow_html=True)

    # ── Download Results ───────────────────────────────────────────────────────
    if results:
        st.divider()
        st.markdown('<div class="section-title">📥 Export Your Results</div>', unsafe_allow_html=True)

        export_data = []
        for course, sc in results:
            export_data.append({
                "Course": course.name,
                "Faculty": course.faculty,
                "Match Score (%)": sc,
                "Match Level": get_match_label(sc)[0],
                "Duration": course.duration,
                "Min Mean Grade": mean_to_grade(course.min_points),
                "Universities": " | ".join(course.universities),
                "Career Paths": " | ".join(course.career_paths),
            })
        df_export = pd.DataFrame(export_data)
        csv = df_export.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download Course Matches as CSV",
            data=csv,
            file_name=f"kcse_course_matches_{mean_grade}.csv",
            mime="text/csv",
            use_container_width=False
        )

# ── Footer ────────────────────────────────────────────────────────────────────
st.divider()
st.markdown("""
<p style="color:#334155; font-size:0.78rem; text-align:center">
KCSE Course Predictor · Based on KUCCPS cutoff points and public university admission requirements · For guidance only — verify with official KUCCPS portal
</p>""", unsafe_allow_html=True)
