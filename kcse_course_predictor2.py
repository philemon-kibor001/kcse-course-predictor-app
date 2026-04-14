import streamlit as st
import pandas as pd
from dataclasses import dataclass
from typing import List, Dict, Optional

st.set_page_config(
    page_title="KCSE Course Predictor Kenya",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.hero {
    background: linear-gradient(135deg, #0f2035 0%, #1a3a5c 100%);
    border-radius: 14px; padding: 2rem 2.5rem; margin-bottom: 1.5rem;
    border: 1px solid rgba(96,165,250,0.3);
}
.hero h1 { color: #60a5fa; font-size: 2rem; margin: 0 0 .4rem 0; }
.hero p  { color: #94a3b8; margin: 0; font-size: 1rem; }

.metric-card {
    background: #1e293b; border: 1px solid #334155;
    border-radius: 12px; padding: 1rem 1.2rem; text-align: center;
}
.metric-val { font-size: 1.9rem; font-weight: 700; }
.metric-lbl { font-size: 0.72rem; color: #64748b; text-transform: uppercase; letter-spacing:.07em; margin-top:2px; }

.badge {
    display:inline-block; padding:2px 10px; border-radius:99px;
    font-size:.73rem; font-weight:700; letter-spacing:.04em;
}
.b-green  { background:rgba(52,211,153,.15);  color:#34d399; border:1px solid rgba(52,211,153,.3);  }
.b-blue   { background:rgba(96,165,250,.15);  color:#60a5fa; border:1px solid rgba(96,165,250,.3);  }
.b-yellow { background:rgba(251,191,36,.15);  color:#fbbf24; border:1px solid rgba(251,191,36,.3);  }
.b-orange { background:rgba(249,115,22,.15);  color:#fb923c; border:1px solid rgba(249,115,22,.3);  }
.b-red    { background:rgba(239,68,68,.15);   color:#f87171; border:1px solid rgba(239,68,68,.3);   }
.b-purple { background:rgba(167,139,250,.15); color:#a78bfa; border:1px solid rgba(167,139,250,.3); }

footer {visibility:hidden;}
</style>
""", unsafe_allow_html=True)

# ─── Grade System ─────────────────────────────────────────────────────────────
GRADE_POINTS = {
    "A": 12, "A-": 11,
    "B+": 10, "B": 9, "B-": 8,
    "C+": 7, "C": 6, "C-": 5,
    "D+": 4, "D": 3, "D-": 2,
    "E": 1,
}
ALL_GRADES = list(GRADE_POINTS.keys())

def gp(g: str) -> int:
    return GRADE_POINTS.get(g, 0)

def pts_to_grade(pts: float) -> str:
    for grade, p in GRADE_POINTS.items():
        if pts >= p:
            return grade
    return "E"

def mean_color(pts: float) -> str:
    if pts >= 10: return "#34d399"
    if pts >= 8:  return "#60a5fa"
    if pts >= 6:  return "#fbbf24"
    if pts >= 4:  return "#fb923c"
    return "#ef4444"

# ─── Subjects ────────────────────────────────────────────────────────────────
SUBJECTS = [
    ("Mathematics", "core"),
    ("English", "core"),
    ("Kiswahili", "core"),
    ("Biology", "science"),
    ("Chemistry", "science"),
    ("Physics", "science"),
    ("History & Government", "humanities"),
    ("Geography", "humanities"),
    ("Christian Religious Education", "humanities"),
    ("Islamic Religious Education", "humanities"),
    ("Home Science", "technical"),
    ("Agriculture", "technical"),
    ("Business Studies", "business"),
    ("Computer Studies", "technical"),
    ("Art & Design", "creative"),
    ("Music", "creative"),
    ("French", "language"),
    ("German", "language"),
    ("Arabic", "language"),
]

# ─── Course Dataclass ─────────────────────────────────────────────────────────
@dataclass
class Course:
    name: str
    faculty: str
    track: str
    level: str
    institutions: List[str]
    min_mean_pts: int
    required: Dict[str, int]
    preferred: List[str]
    duration: str
    description: str
    careers: List[str]

# ─── Course Database ──────────────────────────────────────────────────────────
COURSES: List[Course] = [

    # ══ UNIVERSITY DEGREES ══════════════════════════════════════════════════

    # Health Sciences
    Course("Bachelor of Medicine & Surgery (MBChB)", "Health Sciences", "University", "Degree",
           ["University of Nairobi", "Moi University", "JKUAT", "Mount Kenya University", "Kabarak University"],
           10, {"Biology":10,"Chemistry":10,"Mathematics":8,"Physics":8,"English":8}, ["Biology","Chemistry","Physics"],
           "6 years", "Train as a medical doctor — diagnosis, surgery, and patient care.",
           ["Medical Doctor","Surgeon","Specialist","Public Health Officer"]),

    Course("Bachelor of Pharmacy", "Health Sciences", "University", "Degree",
           ["University of Nairobi","Kenyatta University","JKUAT","Mount Kenya University"],
           9, {"Biology":9,"Chemistry":10,"Mathematics":7,"English":7}, ["Chemistry","Biology"],
           "5 years", "Drug development, dispensing, and pharmaceutical care.",
           ["Pharmacist","Clinical Researcher","Drug Regulatory Officer"]),

    Course("Bachelor of Nursing", "Health Sciences", "University", "Degree",
           ["Kenyatta University","JKUAT","Mount Kenya University","Aga Khan University"],
           7, {"Biology":8,"Chemistry":7,"English":7}, ["Biology","Chemistry"],
           "4 years", "Patient care, community health, and midwifery.",
           ["Registered Nurse","Midwife","Community Health Officer"]),

    Course("Bachelor of Dental Surgery (BDS)", "Health Sciences", "University", "Degree",
           ["University of Nairobi"],
           10, {"Biology":10,"Chemistry":10,"Mathematics":8,"Physics":8}, ["Biology","Chemistry"],
           "5 years", "Oral health, dental surgery, and prosthodontics.",
           ["Dentist","Oral Surgeon","Orthodontist"]),

    Course("Bachelor of Veterinary Medicine (BVM)", "Health Sciences", "University", "Degree",
           ["University of Nairobi"],
           9, {"Biology":10,"Chemistry":9,"Physics":8,"Mathematics":8}, ["Biology","Chemistry"],
           "5 years", "Animal health, wildlife medicine, and veterinary surgery.",
           ["Veterinary Surgeon","Wildlife Officer","Animal Health Inspector"]),

    Course("Bachelor of Medical Laboratory Sciences", "Health Sciences", "University", "Degree",
           ["Kenyatta University","JKUAT","Mount Kenya University"],
           8, {"Biology":9,"Chemistry":8,"Mathematics":7}, ["Biology","Chemistry"],
           "4 years", "Diagnostic testing, pathology, and laboratory management.",
           ["Medical Lab Scientist","Pathologist","Blood Bank Officer"]),

    Course("Bachelor of Physiotherapy", "Health Sciences", "University", "Degree",
           ["University of Nairobi","JKUAT","Kenyatta University"],
           8, {"Biology":8,"Chemistry":7,"Physics":7}, ["Biology","Physics"],
           "4 years", "Physical rehabilitation and movement therapy.",
           ["Physiotherapist","Sports Therapist","Rehabilitation Officer"]),

    Course("Bachelor of Public Health", "Health Sciences", "University", "Degree",
           ["Kenyatta University","JKUAT","Maseno University","Mount Kenya University"],
           7, {"Biology":7,"English":7,"Mathematics":6}, ["Biology","Geography"],
           "4 years", "Epidemiology, health policy, and community health.",
           ["Public Health Officer","Epidemiologist","Health Inspector"]),

    Course("Bachelor of Nutritional Sciences", "Health Sciences", "University", "Degree",
           ["University of Nairobi","Kenyatta University","Egerton University"],
           7, {"Biology":7,"Chemistry":7,"Home Science":7}, ["Biology","Chemistry"],
           "4 years", "Human nutrition, dietetics, and food security.",
           ["Nutritionist","Dietitian","Food Safety Officer"]),

    Course("Bachelor of Health Records & Information Management", "Health Sciences", "University", "Degree",
           ["Kenyatta University","Mount Kenya University"],
           7, {"English":7,"Mathematics":7,"Biology":6}, ["Mathematics","Computer Studies"],
           "4 years", "Patient records, coding, and hospital information systems.",
           ["Health Records Officer","Health Informatics Analyst"]),

    # Engineering
    Course("Bachelor of Engineering – Civil", "Engineering", "University", "Degree",
           ["University of Nairobi","JKUAT","Moi University","Dedan Kimathi University","Technical University of Kenya"],
           9, {"Mathematics":10,"Physics":9,"Chemistry":8,"English":7}, ["Mathematics","Physics"],
           "5 years", "Roads, bridges, dams, and structural infrastructure.",
           ["Civil Engineer","Structural Engineer","Project Manager","Urban Planner"]),

    Course("Bachelor of Engineering – Electrical & Electronics", "Engineering", "University", "Degree",
           ["University of Nairobi","JKUAT","Dedan Kimathi University","Moi University"],
           9, {"Mathematics":10,"Physics":10,"English":7}, ["Mathematics","Physics"],
           "5 years", "Power systems, electronics, and telecommunications.",
           ["Electrical Engineer","Power Systems Analyst","Telecom Engineer"]),

    Course("Bachelor of Engineering – Mechanical", "Engineering", "University", "Degree",
           ["University of Nairobi","JKUAT","Moi University","Dedan Kimathi University"],
           9, {"Mathematics":10,"Physics":9,"Chemistry":7}, ["Mathematics","Physics"],
           "5 years", "Machines, manufacturing, and thermal systems.",
           ["Mechanical Engineer","Manufacturing Engineer","Automotive Engineer"]),

    Course("Bachelor of Engineering – Chemical", "Engineering", "University", "Degree",
           ["University of Nairobi","JKUAT"],
           9, {"Mathematics":9,"Chemistry":10,"Physics":8}, ["Chemistry","Mathematics"],
           "5 years", "Industrial chemical processes, petroleum, and materials.",
           ["Chemical Engineer","Process Engineer","Petroleum Engineer"]),

    Course("Bachelor of Engineering – Agricultural", "Engineering", "University", "Degree",
           ["University of Nairobi","Egerton University","JKUAT"],
           8, {"Mathematics":9,"Physics":8,"Biology":7,"Agriculture":7}, ["Mathematics","Physics"],
           "5 years", "Irrigation, farm machinery, and post-harvest technology.",
           ["Agricultural Engineer","Irrigation Specialist"]),

    Course("Bachelor of Engineering – Aerospace", "Engineering", "University", "Degree",
           ["University of Nairobi"],
           10, {"Mathematics":11,"Physics":10,"Chemistry":8}, ["Mathematics","Physics"],
           "5 years", "Aircraft design, avionics, and propulsion systems.",
           ["Aerospace Engineer","Avionics Engineer"]),

    Course("Bachelor of Engineering – Environmental", "Engineering", "University", "Degree",
           ["University of Nairobi","JKUAT","Kenyatta University"],
           8, {"Mathematics":9,"Chemistry":8,"Biology":7,"Geography":7}, ["Chemistry","Mathematics"],
           "5 years", "Water treatment, waste management, and pollution control.",
           ["Environmental Engineer","Water Engineer","Sanitation Engineer"]),

    Course("Bachelor of Technology – Mechatronics", "Engineering", "University", "Degree",
           ["JKUAT","Dedan Kimathi University","Technical University of Kenya"],
           8, {"Mathematics":9,"Physics":9}, ["Mathematics","Physics","Computer Studies"],
           "4 years", "Robotics, automation, and embedded systems.",
           ["Mechatronics Engineer","Robotics Engineer","Automation Specialist"]),

    # ICT
    Course("Bachelor of Science – Computer Science", "ICT", "University", "Degree",
           ["University of Nairobi","Strathmore University","JKUAT","Kenyatta University","USIU-Africa"],
           8, {"Mathematics":9,"Physics":7,"English":7}, ["Mathematics","Computer Studies"],
           "4 years", "Software engineering, AI, data science, and systems.",
           ["Software Developer","Data Scientist","AI Engineer","CTO"]),

    Course("Bachelor of Science – Information Technology", "ICT", "University", "Degree",
           ["Strathmore University","USIU-Africa","KCA University","Zetech University","Daystar University"],
           7, {"Mathematics":7,"English":7}, ["Mathematics","Computer Studies"],
           "4 years", "Enterprise ICT, networking, and system administration.",
           ["IT Manager","Systems Analyst","Network Admin","Database Admin"]),

    Course("Bachelor of Science – Software Engineering", "ICT", "University", "Degree",
           ["JKUAT","Strathmore University","Dedan Kimathi University","Mount Kenya University"],
           8, {"Mathematics":9,"Physics":7}, ["Mathematics","Computer Studies"],
           "4 years", "Software design, development, and quality assurance.",
           ["Software Engineer","DevOps Engineer","QA Engineer"]),

    Course("Bachelor of Science – Cybersecurity", "ICT", "University", "Degree",
           ["Strathmore University","KCA University","USIU-Africa"],
           8, {"Mathematics":8,"Physics":7}, ["Mathematics","Computer Studies"],
           "4 years", "Network security, ethical hacking, and digital forensics.",
           ["Cybersecurity Analyst","Ethical Hacker","Forensic Analyst"]),

    Course("Bachelor of Science – Data Science & Analytics", "ICT", "University", "Degree",
           ["Strathmore University","JKUAT","University of Nairobi"],
           8, {"Mathematics":10,"English":7}, ["Mathematics","Computer Studies"],
           "4 years", "Big data, machine learning, and statistical modeling.",
           ["Data Scientist","Business Analyst","ML Engineer"]),

    Course("Bachelor of Science – Telecommunication Engineering", "ICT", "University", "Degree",
           ["University of Nairobi","JKUAT","Dedan Kimathi University"],
           8, {"Mathematics":9,"Physics":9}, ["Mathematics","Physics"],
           "4 years", "Mobile networks, fibre optics, and wireless systems.",
           ["Telecom Engineer","Network Engineer","RF Engineer"]),

    # Business
    Course("Bachelor of Commerce – Accounting", "Business", "University", "Degree",
           ["University of Nairobi","KCA University","Kenyatta University","Strathmore University"],
           7, {"Mathematics":7,"Business Studies":7,"English":8}, ["Mathematics","Business Studies"],
           "4 years", "Financial reporting, auditing, taxation, and corporate finance.",
           ["Accountant","Auditor","CPA","CFO"]),

    Course("Bachelor of Commerce – Finance", "Business", "University", "Degree",
           ["University of Nairobi","Strathmore University","USIU-Africa"],
           7, {"Mathematics":8,"Business Studies":7,"English":7}, ["Mathematics","Business Studies"],
           "4 years", "Investment, banking, financial markets, and corporate finance.",
           ["Financial Analyst","Investment Banker","Banker","Treasurer"]),

    Course("Bachelor of Economics", "Business", "University", "Degree",
           ["University of Nairobi","Kenyatta University","Egerton University","Maseno University"],
           8, {"Mathematics":9,"English":8}, ["Mathematics","Business Studies","Geography"],
           "4 years", "Economic policy, development economics, and financial markets.",
           ["Economist","Policy Analyst","Research Fellow"]),

    Course("Bachelor of Actuarial Science", "Business", "University", "Degree",
           ["University of Nairobi","Kenyatta University","Strathmore University"],
           10, {"Mathematics":11,"English":8}, ["Mathematics","Business Studies"],
           "4 years", "Risk modeling, insurance mathematics, and pensions.",
           ["Actuary","Risk Analyst","Insurance Manager"]),

    Course("Bachelor of Business Administration", "Business", "University", "Degree",
           ["USIU-Africa","Strathmore University","Daystar University","Mount Kenya University"],
           7, {"English":7,"Mathematics":7}, ["Business Studies","Mathematics"],
           "4 years", "Management, strategy, entrepreneurship, and operations.",
           ["Manager","Entrepreneur","Business Consultant","HR Manager"]),

    Course("Bachelor of Science – Marketing", "Business", "University", "Degree",
           ["Kenyatta University","KCA University","Mount Kenya University"],
           6, {"English":7,"Business Studies":6}, ["Business Studies","English"],
           "4 years", "Brand management, digital marketing, and consumer behavior.",
           ["Marketing Manager","Brand Strategist","Digital Marketer"]),

    Course("Bachelor of Procurement & Supply Chain Management", "Business", "University", "Degree",
           ["Kenyatta University","JKUAT","KCA University","Moi University"],
           6, {"Mathematics":6,"English":7,"Business Studies":6}, ["Mathematics","Business Studies"],
           "4 years", "Logistics, procurement, and supply chain operations.",
           ["Procurement Officer","Logistics Manager","Supply Chain Analyst"]),

    Course("Bachelor of Human Resource Management", "Business", "University", "Degree",
           ["Kenyatta University","Mount Kenya University","USIU-Africa"],
           6, {"English":7,"Business Studies":6}, ["English","Business Studies"],
           "4 years", "Talent management, labor relations, and organizational behavior.",
           ["HR Manager","Talent Acquisition","HR Consultant"]),

    # Law
    Course("Bachelor of Laws (LLB)", "Law", "University", "Degree",
           ["University of Nairobi","Strathmore University","Moi University","USIU-Africa","Mount Kenya University"],
           9, {"English":10,"History & Government":9}, ["English","History & Government","Kiswahili"],
           "4 years + pupilage", "Constitutional, commercial, criminal, and international law.",
           ["Advocate","State Counsel","Judge","Legal Consultant"]),

    # Education
    Course("Bachelor of Education – Science", "Education", "University", "Degree",
           ["Kenyatta University","Moi University","Egerton University","Maseno University"],
           7, {"Biology":7,"Chemistry":7,"Mathematics":7,"English":7}, ["Biology","Chemistry","Physics","Mathematics"],
           "4 years", "Train as a secondary school science teacher.",
           ["Secondary Teacher","Education Officer","Curriculum Developer"]),

    Course("Bachelor of Education – Arts", "Education", "University", "Degree",
           ["Kenyatta University","Moi University","Maseno University","Kisii University"],
           6, {"English":7,"History & Government":7}, ["English","History & Government","Kiswahili"],
           "4 years", "Humanities, languages, and social studies teaching.",
           ["Secondary Teacher","School Administrator","Curriculum Developer"]),

    Course("Bachelor of Early Childhood Education", "Education", "University", "Degree",
           ["Kenyatta University","Mount Kenya University","Catholic University of East Africa"],
           5, {"English":6}, ["English","Home Science"],
           "4 years", "Pre-school and early childhood development and education.",
           ["ECD Teacher","Head Teacher","Child Development Officer"]),

    Course("Bachelor of Special Needs Education", "Education", "University", "Degree",
           ["Kenyatta University","University of Nairobi"],
           5, {"English":6}, ["English"],
           "4 years", "Teaching learners with physical, sensory, and intellectual disabilities.",
           ["Special Needs Teacher","Educational Therapist"]),

    # Agriculture & Environment
    Course("Bachelor of Agriculture", "Agriculture", "University", "Degree",
           ["University of Nairobi","Egerton University","Moi University","JKUAT","Kisii University"],
           6, {"Biology":7,"Chemistry":7,"Agriculture":7,"Mathematics":6}, ["Biology","Chemistry","Agriculture"],
           "4 years", "Crop science, livestock, soil science, and agribusiness.",
           ["Agronomist","Farm Manager","Food Scientist","Agricultural Officer"]),

    Course("Bachelor of Agribusiness Management", "Agriculture", "University", "Degree",
           ["Egerton University","University of Nairobi","JKUAT"],
           6, {"Business Studies":6,"Agriculture":7,"Mathematics":6}, ["Agriculture","Business Studies"],
           "4 years", "Farm enterprise, value chains, and agricultural trade.",
           ["Agribusiness Manager","Agricultural Banker","Farm Consultant"]),

    Course("Bachelor of Food Science & Technology", "Agriculture", "University", "Degree",
           ["University of Nairobi","Kenyatta University","Egerton University","JKUAT"],
           7, {"Biology":7,"Chemistry":8,"Mathematics":6}, ["Chemistry","Biology"],
           "4 years", "Food processing, quality control, and food safety.",
           ["Food Scientist","Quality Assurance Manager","Food Technologist"]),

    Course("Bachelor of Environmental Science", "Environmental", "University", "Degree",
           ["University of Nairobi","Kenyatta University","Egerton University","Maseno University"],
           7, {"Biology":7,"Chemistry":7,"Geography":7}, ["Biology","Chemistry","Geography"],
           "4 years", "Environmental management, conservation, and climate change.",
           ["Environmental Officer","Climate Analyst","Conservation Manager"]),

    Course("Bachelor of Natural Resource Management", "Environmental", "University", "Degree",
           ["University of Nairobi","Egerton University","Moi University"],
           6, {"Biology":7,"Geography":7}, ["Biology","Geography","Agriculture"],
           "4 years", "Forests, water, wildlife, and land resources.",
           ["NRM Officer","Forest Officer","Wildlife Warden"]),

    Course("Bachelor of Meteorology", "Environmental", "University", "Degree",
           ["University of Nairobi"],
           8, {"Mathematics":9,"Physics":8,"Geography":7}, ["Mathematics","Physics"],
           "4 years", "Weather forecasting, climate science, and atmospheric research.",
           ["Meteorologist","Climate Scientist","Aviation Weather Officer"]),

    # Built Environment
    Course("Bachelor of Architecture", "Built Environment", "University", "Degree",
           ["University of Nairobi","Technical University of Kenya"],
           8, {"Mathematics":9,"Physics":8,"Art & Design":9,"English":7}, ["Mathematics","Art & Design","Physics"],
           "5 years", "Architectural design, urban planning, and built environment.",
           ["Architect","Urban Planner","Interior Designer"]),

    Course("Bachelor of Real Estate", "Built Environment", "University", "Degree",
           ["University of Nairobi","Kenyatta University"],
           7, {"Mathematics":7,"English":7,"Geography":6}, ["Mathematics","Geography"],
           "4 years", "Property valuation, land economics, and real estate markets.",
           ["Real Estate Valuer","Property Manager","Land Economist"]),

    Course("Bachelor of Urban & Regional Planning", "Built Environment", "University", "Degree",
           ["University of Nairobi","Technical University of Kenya"],
           7, {"Mathematics":7,"Geography":7,"English":7}, ["Geography","Mathematics"],
           "4 years", "Land use planning, city design, and regional development.",
           ["Urban Planner","Town Planner","Development Control Officer"]),

    Course("Bachelor of Quantity Surveying", "Built Environment", "University", "Degree",
           ["University of Nairobi","Technical University of Kenya"],
           7, {"Mathematics":8,"Physics":7,"English":7}, ["Mathematics","Physics"],
           "4 years", "Construction cost estimation, procurement, and contract management.",
           ["Quantity Surveyor","Cost Engineer","Project Estimator"]),

    # Social Sciences
    Course("Bachelor of Arts – Sociology", "Social Sciences", "University", "Degree",
           ["University of Nairobi","Kenyatta University","Moi University","Maseno University"],
           5, {"English":7}, ["English","History & Government"],
           "4 years", "Social structures, culture, and community dynamics.",
           ["Sociologist","Community Developer","Social Researcher"]),

    Course("Bachelor of Arts – Political Science", "Social Sciences", "University", "Degree",
           ["University of Nairobi","Kenyatta University","Moi University"],
           6, {"History & Government":8,"English":7}, ["History & Government","English"],
           "4 years", "Political theory, governance, international relations.",
           ["Political Scientist","Diplomat","Policy Analyst"]),

    Course("Bachelor of Arts – Psychology", "Social Sciences", "University", "Degree",
           ["Kenyatta University","Daystar University","USIU-Africa","Catholic University of EA"],
           6, {"English":7,"Biology":6}, ["English","Biology"],
           "4 years", "Human behavior, counseling, and mental health.",
           ["Psychologist","Counselor","HR Specialist","Therapist"]),

    Course("Bachelor of Social Work", "Social Sciences", "University", "Degree",
           ["University of Nairobi","Kenyatta University","Catholic University of EA"],
           5, {"English":7}, ["History & Government","Christian Religious Education"],
           "4 years", "Community development, counseling, and social welfare.",
           ["Social Worker","NGO Officer","Community Developer","Counselor"]),

    Course("Bachelor of Arts – Geography", "Social Sciences", "University", "Degree",
           ["University of Nairobi","Kenyatta University","Egerton University"],
           6, {"Geography":8,"Mathematics":6,"English":7}, ["Geography","Mathematics"],
           "4 years", "Physical and human geography, GIS, and spatial analysis.",
           ["GIS Analyst","Cartographer","Land Surveyor","Geography Teacher"]),

    Course("Bachelor of Arts – History", "Social Sciences", "University", "Degree",
           ["University of Nairobi","Kenyatta University","Moi University"],
           5, {"History & Government":7,"English":7}, ["History & Government","English"],
           "4 years", "African history, archives, and heritage management.",
           ["Historian","Archivist","Museum Curator","Researcher"]),

    # Media & Arts
    Course("Bachelor of Journalism & Mass Communication", "Media", "University", "Degree",
           ["University of Nairobi","Daystar University","USIU-Africa","Moi University"],
           6, {"English":8,"Kiswahili":7}, ["English","History & Government"],
           "4 years", "Media production, reporting, digital journalism.",
           ["Journalist","Media Producer","PR Officer","Content Creator"]),

    Course("Bachelor of Film & Theatre Arts", "Media", "University", "Degree",
           ["Kenyatta University","Technical University of Kenya"],
           5, {"English":7,"Art & Design":7}, ["Art & Design","Music","English"],
           "4 years", "Filmmaking, scriptwriting, theatre production.",
           ["Filmmaker","Director","Scriptwriter","Actor"]),

    Course("Bachelor of Music", "Arts", "University", "Degree",
           ["Kenyatta University","University of Nairobi"],
           5, {"Music":8,"English":6}, ["Music","Art & Design"],
           "4 years", "Music performance, composition, and music education.",
           ["Musician","Music Teacher","Composer","Producer"]),

    Course("Bachelor of Fine Art & Design", "Arts", "University", "Degree",
           ["Kenyatta University","Technical University of Kenya","University of Nairobi"],
           5, {"Art & Design":8,"English":6}, ["Art & Design"],
           "4 years", "Visual arts, graphic design, and creative industries.",
           ["Graphic Designer","Illustrator","Art Director","Creative Director"]),

    # Tourism
    Course("Bachelor of Hospitality Management", "Tourism", "University", "Degree",
           ["Kenyatta University","Moi University","Kenya Utalii College","Strathmore University"],
           5, {"English":6,"Home Science":6}, ["Home Science","Business Studies"],
           "4 years", "Hotel management, tourism, catering, and events.",
           ["Hotel Manager","Tour Operator","Event Planner","Chef Manager"]),

    Course("Bachelor of Tourism Management", "Tourism", "University", "Degree",
           ["Kenyatta University","Moi University","Maseno University"],
           5, {"English":6,"Geography":6}, ["Geography","English"],
           "4 years", "Tourism planning, wildlife tourism, and destination management.",
           ["Tourism Officer","Tour Guide","Destination Manager","Travel Agent"]),

    # Pure Sciences
    Course("Bachelor of Science – Biology", "Pure Sciences", "University", "Degree",
           ["University of Nairobi","Kenyatta University","Egerton University"],
           7, {"Biology":8,"Chemistry":7,"Mathematics":6}, ["Biology","Chemistry"],
           "4 years", "Ecology, genetics, microbiology, and biotechnology.",
           ["Biologist","Microbiologist","Lab Researcher","Biotechnologist"]),

    Course("Bachelor of Science – Chemistry", "Pure Sciences", "University", "Degree",
           ["University of Nairobi","Kenyatta University","Egerton University"],
           7, {"Chemistry":9,"Mathematics":7,"Physics":7}, ["Chemistry","Mathematics"],
           "4 years", "Analytical, organic, and industrial chemistry.",
           ["Chemist","Lab Analyst","Quality Chemist","Pharmaceutical Chemist"]),

    Course("Bachelor of Science – Physics", "Pure Sciences", "University", "Degree",
           ["University of Nairobi","Kenyatta University","Egerton University"],
           7, {"Physics":9,"Mathematics":9}, ["Physics","Mathematics"],
           "4 years", "Applied physics, photonics, and theoretical science.",
           ["Physicist","Radiographer","Research Scientist"]),

    Course("Bachelor of Science – Mathematics", "Pure Sciences", "University", "Degree",
           ["University of Nairobi","Kenyatta University","Egerton University","JKUAT"],
           7, {"Mathematics":10}, ["Mathematics","Physics"],
           "4 years", "Pure and applied mathematics, statistics, and operations research.",
           ["Mathematician","Statistician","Data Analyst","Actuarial Analyst"]),

    Course("Bachelor of Science – Statistics", "Pure Sciences", "University", "Degree",
           ["University of Nairobi","JKUAT","Kenyatta University"],
           7, {"Mathematics":9,"English":7}, ["Mathematics"],
           "4 years", "Statistical analysis, surveys, and research methods.",
           ["Statistician","Data Analyst","Census Officer","Research Analyst"]),

    Course("Bachelor of Science – Biochemistry", "Pure Sciences", "University", "Degree",
           ["University of Nairobi","Kenyatta University","JKUAT"],
           8, {"Biology":8,"Chemistry":9,"Mathematics":6}, ["Biology","Chemistry"],
           "4 years", "Molecular biology, enzymology, and biotechnology.",
           ["Biochemist","Lab Researcher","Biotech Scientist"]),

    # ══ TVET DIPLOMAS ═══════════════════════════════════════════════════════

    Course("Diploma in Clinical Medicine", "Health Sciences", "TVET", "Diploma",
           ["Kenya Medical Training College (KMTC) – all campuses"],
           6, {"Biology":6,"Chemistry":6,"English":5}, ["Biology","Chemistry"],
           "3 years", "Clinical diagnosis and primary healthcare in public facilities.",
           ["Clinical Officer","Medical Assistant"]),

    Course("Diploma in Nursing", "Health Sciences", "TVET", "Diploma",
           ["KMTC – all campuses","Aga Khan Hospital School","Nairobi Hospital School of Nursing"],
           5, {"Biology":5,"Chemistry":5,"English":5}, ["Biology","Chemistry"],
           "3 years", "Patient care, maternal health, and community nursing.",
           ["Enrolled Nurse","Community Nurse","Midwife"]),

    Course("Diploma in Pharmacy", "Health Sciences", "TVET", "Diploma",
           ["KMTC – Nairobi","KMTC – Kisumu","Mount Kenya University College"],
           5, {"Biology":5,"Chemistry":6,"Mathematics":4}, ["Biology","Chemistry"],
           "2 years", "Dispensing medicines, pharmaceutical care, and inventory.",
           ["Pharmaceutical Technician","Pharmacy Technologist"]),

    Course("Diploma in Medical Laboratory", "Health Sciences", "TVET", "Diploma",
           ["KMTC – all campuses"],
           5, {"Biology":5,"Chemistry":5,"Mathematics":4}, ["Biology","Chemistry"],
           "3 years", "Clinical lab testing, pathology, and sample analysis.",
           ["Medical Lab Technician","Lab Assistant"]),

    Course("Diploma in Health Records & Information", "Health Sciences", "TVET", "Diploma",
           ["KMTC – all campuses"],
           4, {"English":5,"Mathematics":4}, ["Mathematics","English"],
           "2 years", "Patient records, coding, and hospital data management.",
           ["Health Records Technician"]),

    Course("Diploma in Orthopaedic Technology", "Health Sciences", "TVET", "Diploma",
           ["KMTC – Nairobi","KMTC – Mombasa"],
           5, {"Biology":5,"Physics":5,"Mathematics":4}, ["Biology","Physics"],
           "3 years", "Casting, splinting, and prosthetics & orthotics.",
           ["Orthopaedic Technologist"]),

    Course("Diploma in Nutrition & Dietetics", "Health Sciences", "TVET", "Diploma",
           ["KMTC – all campuses"],
           5, {"Biology":5,"Home Science":5,"Chemistry":4}, ["Biology","Home Science"],
           "3 years", "Community nutrition, therapeutic diets, and food safety.",
           ["Nutrition Technician","Community Nutritionist"]),

    Course("Diploma in Environmental Health", "Health Sciences", "TVET", "Diploma",
           ["KMTC – all campuses"],
           5, {"Biology":5,"Chemistry":5}, ["Biology","Geography"],
           "3 years", "Water sanitation, hygiene, and environmental health inspection.",
           ["Environmental Health Officer","Sanitarian","Public Health Technician"]),

    Course("Diploma in Civil Engineering", "Engineering", "TVET", "Diploma",
           ["Kenya Institute of Highways & Building Technology","National Polytechnic","Rift Valley Technical"],
           5, {"Mathematics":6,"Physics":5}, ["Mathematics","Physics"],
           "3 years", "Road construction, structural work, and site supervision.",
           ["Civil Engineering Technician","Site Supervisor","Roads Technician"]),

    Course("Diploma in Electrical & Electronics Engineering", "Engineering", "TVET", "Diploma",
           ["Kenya Power Training School","National Polytechnic","Rift Valley Technical"],
           5, {"Mathematics":6,"Physics":6}, ["Mathematics","Physics"],
           "3 years", "Power installations, wiring, and electronic systems.",
           ["Electrical Technician","Power Systems Technician"]),

    Course("Diploma in Mechanical Engineering", "Engineering", "TVET", "Diploma",
           ["National Polytechnic","Rift Valley Technical","Kenya Coast National Polytechnic"],
           5, {"Mathematics":6,"Physics":5}, ["Mathematics","Physics"],
           "3 years", "Machine maintenance, fabrication, and manufacturing.",
           ["Mechanical Technician","Plant Technician","Fitter Turner"]),

    Course("Diploma in Automotive Engineering", "Engineering", "TVET", "Diploma",
           ["Kenya National Polytechnic","Rift Valley Technical"],
           4, {"Mathematics":5,"Physics":5}, ["Mathematics","Physics"],
           "3 years", "Vehicle maintenance, engine overhaul, and auto-electrics.",
           ["Automotive Technician","Garage Supervisor","Vehicle Inspector"]),

    Course("Diploma in Building Technology", "Built Environment", "TVET", "Diploma",
           ["KIHBT","Kenya National Polytechnic","all County TTIs"],
           4, {"Mathematics":5,"Physics":5}, ["Mathematics","Physics"],
           "3 years", "Construction technology, masonry, and site management.",
           ["Building Technician","Construction Supervisor"]),

    Course("Diploma in ICT", "ICT", "TVET", "Diploma",
           ["Kenya National Polytechnic","Rift Valley Technical","Zetech University College","KCA University College"],
           4, {"Mathematics":5,"English":5}, ["Mathematics","Computer Studies"],
           "2 years", "Computer networking, software support, and web development.",
           ["ICT Technician","Web Developer","Network Technician"]),

    Course("Diploma in Accountancy", "Business", "TVET", "Diploma",
           ["Kenya National Polytechnic","Rift Valley Technical","all major TTIs"],
           4, {"Mathematics":5,"English":5,"Business Studies":4}, ["Mathematics","Business Studies"],
           "2 years", "Bookkeeping, taxation, and financial accounting.",
           ["Accounts Clerk","Bookkeeper","Tax Assistant"]),

    Course("Diploma in Business Management", "Business", "TVET", "Diploma",
           ["Kenya National Polytechnic","all major TTIs and TVETs"],
           4, {"English":5,"Mathematics":4}, ["Business Studies","English"],
           "2 years", "Enterprise management, customer service, and operations.",
           ["Business Officer","Office Administrator","Entrepreneur"]),

    Course("Diploma in Secretarial Studies", "Business", "TVET", "Diploma",
           ["Kenya National Polytechnic","Rift Valley Technical","all major TTIs"],
           3, {"English":5,"Kiswahili":4}, ["English"],
           "2 years", "Office administration, typing, and records management.",
           ["Secretary","Office Administrator","PA"]),

    Course("Diploma in Agriculture", "Agriculture", "TVET", "Diploma",
           ["Egerton University College","Embu University College","all Agricultural TTIs"],
           4, {"Biology":5,"Agriculture":5,"Chemistry":4}, ["Biology","Agriculture"],
           "2 years", "Crop production, animal husbandry, and farm management.",
           ["Agricultural Technician","Farm Supervisor","Extension Officer"]),

    Course("Diploma in Food & Beverage Production", "Tourism", "TVET", "Diploma",
           ["Kenya Utalii College","all Hospitality TTIs"],
           3, {"English":4,"Home Science":4}, ["Home Science"],
           "2 years", "Professional cookery, pastry, and food service management.",
           ["Chef","Cook","Food & Beverage Supervisor"]),

    Course("Diploma in Catering & Accommodation", "Tourism", "TVET", "Diploma",
           ["Kenya Utalii College","Rift Valley Technical","all Hospitality TTIs"],
           3, {"English":4,"Home Science":4}, ["Home Science","English"],
           "2 years", "Hotel housekeeping, front office, and catering operations.",
           ["Hotel Attendant","Front Office Officer","Housekeeper"]),

    Course("Diploma in Fashion Design & Garment Making", "Arts", "TVET", "Diploma",
           ["Kenya National Polytechnic","all TTIs"],
           3, {"Home Science":4,"Art & Design":4}, ["Home Science","Art & Design"],
           "2 years", "Clothing design, pattern making, and fashion retail.",
           ["Fashion Designer","Tailor","Fashion Retailer"]),

    Course("Diploma in Journalism & Media", "Media", "TVET", "Diploma",
           ["Kenya Institute of Mass Communication (KIMC)","Daystar University College"],
           4, {"English":6,"Kiswahili":4}, ["English"],
           "2 years", "Radio, TV, print, and digital media production.",
           ["Radio Presenter","Journalist","Media Technician"]),

    Course("Diploma in Social Work & Community Development", "Social Sciences", "TVET", "Diploma",
           ["Kenya National Polytechnic","all County TTIs"],
           3, {"English":5}, ["English","History & Government"],
           "2 years", "Community mobilisation, welfare, and youth programs.",
           ["Community Development Officer","Social Work Aide"]),

    Course("Diploma in Early Childhood Development (ECD)", "Education", "TVET", "Diploma",
           ["all TTIs countrywide"],
           3, {"English":4}, ["English"],
           "2 years", "Pre-school teaching and child development activities.",
           ["ECD Teacher","Nursery Teacher"]),

    Course("Diploma in Supply Chain Management", "Business", "TVET", "Diploma",
           ["Kenya National Polytechnic","KCA University College","all TTIs"],
           4, {"Mathematics":5,"English":5,"Business Studies":4}, ["Mathematics","Business Studies"],
           "2 years", "Logistics, procurement, warehousing, and inventory management.",
           ["Store Keeper","Procurement Assistant","Logistics Officer"]),

    Course("Diploma in Human Resource Management", "Business", "TVET", "Diploma",
           ["Kenya National Polytechnic","all TTIs"],
           4, {"English":5,"Business Studies":4}, ["English","Business Studies"],
           "2 years", "Personnel administration, payroll, and employee relations.",
           ["HR Assistant","Payroll Officer","Personnel Clerk"]),

    Course("Diploma in Tourism & Hospitality Management", "Tourism", "TVET", "Diploma",
           ["Kenya Utalii College","all Hospitality TTIs"],
           4, {"English":5,"Geography":4}, ["English","Geography"],
           "2 years", "Tourism operations, hotel front office, and tour guiding.",
           ["Tour Guide","Travel Agent","Hospitality Officer"]),

    # ══ TVET CERTIFICATES ═══════════════════════════════════════════════════

    Course("Certificate in Plumbing & Water Technology", "Engineering", "TVET", "Certificate",
           ["all County TTIs countrywide"],
           2, {"Mathematics":3,"Physics":3}, ["Mathematics","Physics"],
           "1 year", "Pipe fitting, water supply, and sanitation installation.",
           ["Plumber","Water Technician"]),

    Course("Certificate in Electrical Installation", "Engineering", "TVET", "Certificate",
           ["all County TTIs countrywide","Kenya Power Training School"],
           2, {"Mathematics":3,"Physics":3}, ["Mathematics","Physics"],
           "1 year", "Domestic and commercial electrical wiring and installation.",
           ["Electrician","Wiring Technician"]),

    Course("Certificate in Welding & Fabrication", "Engineering", "TVET", "Certificate",
           ["all County TTIs countrywide"],
           2, {"Mathematics":3,"Physics":2}, ["Mathematics"],
           "1 year", "Metal cutting, welding, and structural fabrication.",
           ["Welder","Metal Fabricator"]),

    Course("Certificate in Masonry & Bricklaying", "Built Environment", "TVET", "Certificate",
           ["all County TTIs countrywide"],
           1, {}, [],
           "1 year", "Building walls, laying blocks, and finishing.",
           ["Mason","Bricklayer"]),

    Course("Certificate in Hairdressing & Beauty Therapy", "Arts", "TVET", "Certificate",
           ["all TTIs countrywide"],
           1, {"English":2}, [],
           "1 year", "Hair styling, cosmetology, and beauty services.",
           ["Hairdresser","Beautician","Salon Owner"]),

    Course("Certificate in Tailoring & Dressmaking", "Arts", "TVET", "Certificate",
           ["all TTIs countrywide"],
           1, {}, [],
           "1 year", "Sewing, alterations, and basic garment construction.",
           ["Tailor","Dressmaker"]),

    Course("Certificate in Motor Vehicle Mechanics", "Engineering", "TVET", "Certificate",
           ["all County TTIs countrywide"],
           2, {"Mathematics":3}, ["Mathematics"],
           "1 year", "Basic vehicle maintenance and repair.",
           ["Mechanic","Garage Hand"]),

    Course("Certificate in Carpentry & Joinery", "Built Environment", "TVET", "Certificate",
           ["all County TTIs countrywide"],
           1, {}, [],
           "1 year", "Wood cutting, furniture making, and joinery.",
           ["Carpenter","Joiner","Furniture Maker"]),

    Course("Certificate in ICT", "ICT", "TVET", "Certificate",
           ["all TTIs countrywide"],
           2, {"Mathematics":3,"English":2}, [],
           "1 year", "Computer literacy, MS Office, and basic networking.",
           ["Data Entry Clerk","Computer Operator"]),

    Course("Certificate in Food Production", "Tourism", "TVET", "Certificate",
           ["all Hospitality TTIs","Kenya Utalii College"],
           2, {"Home Science":3,"English":2}, ["Home Science"],
           "1 year", "Basic cookery, kitchen hygiene, and food handling.",
           ["Cook","Kitchen Assistant"]),

    Course("Certificate in Agriculture", "Agriculture", "TVET", "Certificate",
           ["all Agricultural TTIs countrywide"],
           2, {"Biology":2,"Agriculture":2}, ["Agriculture","Biology"],
           "1 year", "Basic crop and livestock production.",
           ["Farm Hand","Agricultural Assistant"]),

    Course("Certificate in Business Management", "Business", "TVET", "Certificate",
           ["all TTIs countrywide"],
           2, {"English":3,"Mathematics":2}, ["English","Business Studies"],
           "1 year", "Basic business operations, sales, and record keeping.",
           ["Sales Assistant","Shop Attendant","Entrepreneur"]),

    Course("Certificate in Secretarial & Office Administration", "Business", "TVET", "Certificate",
           ["all TTIs countrywide"],
           2, {"English":4,"Kiswahili":2}, ["English"],
           "1 year", "Typing, filing, and basic office management.",
           ["Office Assistant","Receptionist","Clerk"]),
]

# ─── Helpers ─────────────────────────────────────────────────────────────────
def compute_mean(grades: Dict[str, str]) -> float:
    pts = [gp(g) for g in grades.values() if g]
    return sum(pts) / len(pts) if pts else 0

def match_score(course: Course, grades: Dict[str, str], mean: float) -> Optional[float]:
    if mean < course.min_mean_pts:
        return None
    for subj, min_pt in course.required.items():
        if gp(grades.get(subj, "E")) < min_pt:
            return None
    mean_bonus = min((mean - course.min_mean_pts) * 6, 35)
    pref_bonus = min(sum(5 for s in course.preferred if gp(grades.get(s, "E")) >= 7), 20)
    return round(min(45 + mean_bonus + pref_bonus, 100), 1)

def badge(score: float):
    if score >= 80: return ("Excellent", "b-green")
    if score >= 65: return ("Good", "b-blue")
    if score >= 50: return ("Fair", "b-yellow")
    return ("Possible", "b-orange")

# ─── SIDEBAR ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📝 Your KCSE Grades")
    st.caption("Select grades for subjects you sat. Leave others as —")
    st.divider()

    grades: Dict[str, str] = {}
    core_subjs = [(s, t) for s, t in SUBJECTS if t == "core"]
    opt_subjs = [(s, t) for s, t in SUBJECTS if t != "core"]

    st.markdown("**Compulsory Subjects**")
    for subj, _ in core_subjs:
        g = st.selectbox(subj, ["—"] + ALL_GRADES, key=subj)
        if g != "—":
            grades[subj] = g

    st.markdown("**Optional Subjects**")
    for subj, _ in opt_subjs:
        g = st.selectbox(subj, ["—"] + ALL_GRADES, key=subj)
        if g != "—":
            grades[subj] = g

    st.divider()
    st.markdown("**🔍 Filters**")
    track_filter = st.multiselect("Track", ["University", "TVET"], default=["University", "TVET"])
    faculty_filter = st.multiselect("Faculty / Field", sorted(set(c.faculty for c in COURSES)), default=[])
    level_filter = st.multiselect("Level", ["Degree", "Diploma", "Certificate"], default=[])
    min_match = st.slider("Minimum Match Score (%)", 0, 100, 30, 5)
    go = st.button("🔮 Find My Courses", use_container_width=True, type="primary")

# ─── HERO ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>🎓 KCSE Course Predictor – Kenya</h1>
  <p>Enter your KCSE grades to discover University Degrees and TVET Diplomas/Certificates you qualify for</p>
</div>
""", unsafe_allow_html=True)

# Track guide
col1, col2 = st.columns(2)
with col1:
    st.markdown("""
    <div style="background:#0f2035;border:1px solid rgba(96,165,250,.3);border-radius:10px;padding:1rem 1.2rem;margin-bottom:1rem">
    <span class="badge b-blue">🎓 University Track</span><br><br>
    <small style="color:#94a3b8">
    Mean <strong style="color:#60a5fa">C+ and above</strong> (7+ points)<br>
    Degrees at public & private universities via KUCCPS
    </small>
    </div>""", unsafe_allow_html=True)
with col2:
    st.markdown("""
    <div style="background:#1c1a05;border:1px solid rgba(251,191,36,.3);border-radius:10px;padding:1rem 1.2rem;margin-bottom:1rem">
    <span class="badge b-yellow">🔧 TVET Track</span><br><br>
    <small style="color:#94a3b8">
    Mean <strong style="color:#fbbf24">C and below</strong> (6 points−)<br>
    Diplomas & Certificates at polytechnics & TTIs nationwide
    </small>
    </div>""", unsafe_allow_html=True)

if not grades:
    st.info("👈 **Get started:** Enter your KCSE grades in the sidebar, then click **Find My Courses**")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown('<div class="metric-card"><div class="metric-val">80+</div><div class="metric-lbl">Courses</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="metric-card"><div class="metric-val">2</div><div class="metric-lbl">Tracks</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="metric-card"><div class="metric-val">50+</div><div class="metric-lbl">Institutions</div></div>', unsafe_allow_html=True)
    with c4:
        st.markdown('<div class="metric-card"><div class="metric-val">47</div><div class="metric-lbl">Counties</div></div>', unsafe_allow_html=True)
    st.stop()

# ─── COMPUTE ─────────────────────────────────────────────────────────────────
mean_pts = compute_mean(grades)
mean_grade = pts_to_grade(mean_pts)
mc = mean_color(mean_pts)
inferred_track = "University" if mean_pts >= 7 else "TVET"

# Metrics row
m1, m2, m3, m4 = st.columns(4)
with m1:
    st.markdown(f'<div class="metric-card"><div class="metric-val" style="color:{mc}">{mean_grade}</div><div class="metric-lbl">Mean Grade</div></div>', unsafe_allow_html=True)
with m2:
    st.markdown(f'<div class="metric-card"><div class="metric-val" style="color:{mc}">{mean_pts:.1f}</div><div class="metric-lbl">Mean Points</div></div>', unsafe_allow_html=True)
with m3:
    st.markdown(f'<div class="metric-card"><div class="metric-val">{len(grades)}</div><div class="metric-lbl">Subjects</div></div>', unsafe_allow_html=True)
with m4:
    tc = "#60a5fa" if inferred_track == "University" else "#fbbf24"
    st.markdown(f'<div class="metric-card"><div class="metric-val" style="color:{tc}">{inferred_track}</div><div class="metric-lbl">Your Track</div></div>', unsafe_allow_html=True)

st.divider()

# Subject profile chart
st.markdown("**📊 Subject Grade Profile**")
bar_df = pd.DataFrame({
    "Subject": list(grades.keys()),
    "Points": [gp(v) for v in grades.values()]
}).set_index("Subject")
st.bar_chart(bar_df, height=220)

with st.expander("📋 View Grade Table"):
    df_g = pd.DataFrame([{"Subject": s, "Grade": g, "Points": gp(g)} for s, g in grades.items()])
    st.dataframe(df_g, hide_index=True, use_container_width=True)

st.divider()

# ─── MATCH COURSES ───────────────────────────────────────────────────────────
results = []
for course in COURSES:
    if track_filter and course.track not in track_filter:
        continue
    if faculty_filter and course.faculty not in faculty_filter:
        continue
    if level_filter and course.level not in level_filter:
        continue
    sc = match_score(course, grades, mean_pts)
    if sc is not None and sc >= min_match:
        results.append((course, sc))
results.sort(key=lambda x: x[1], reverse=True)

univ_results = [(c, s) for c, s in results if c.track == "University"]
tvet_results  = [(c, s) for c, s in results if c.track == "TVET"]

st.markdown(
    f'<div style="font-size:1rem;font-weight:700;color:#e2e8f0;margin-bottom:.8rem">'
    f'🎯 <strong>{len(results)}</strong> courses matched &nbsp;|&nbsp; '
    f'🎓 <strong style="color:#60a5fa">{len(univ_results)}</strong> University &nbsp;|&nbsp; '
    f'🔧 <strong style="color:#fbbf24">{len(tvet_results)}</strong> TVET'
    f'</div>', unsafe_allow_html=True
)

if not results:
    st.warning("⚠️ No courses matched. Try entering more subjects or lowering the minimum match score.")
    st.stop()

# ── University Results ───────────────────────────────────────────────────────
if univ_results:
    st.markdown(
        '<div style="font-size:1rem;font-weight:700;color:#60a5fa;'
        'border-left:3px solid #60a5fa;padding-left:.7rem;margin:1rem 0 .8rem 0">'
        '🎓 UNIVERSITY DEGREE COURSES</div>', unsafe_allow_html=True
    )
    for i, (course, sc) in enumerate(univ_results):
        lbl, bcls = badge(sc)
        with st.expander(
            f"{'⭐ ' if sc >= 80 else ''}**{course.name}** — {sc:.0f}% match | {course.faculty} | {course.duration}",
            expanded=(i < 3)
        ):
            c1, c2 = st.columns([3, 1])
            with c1:
                st.markdown(f"**📖** {course.description}")
                st.markdown(f"**🏫 Institutions:** {', '.join(course.institutions[:4])}")
                st.markdown(f"**⏱️ Duration:** {course.duration}")
                st.markdown(f"**💼 Careers:** {', '.join(course.careers)}")
                if course.required:
                    req_rows = []
                    for subj, min_pt in course.required.items():
                        sp = gp(grades.get(subj, "E"))
                        rg = [g for g, p in GRADE_POINTS.items() if p == min_pt][0]
                        req_rows.append({
                            "Subject": subj,
                            "Required": rg,
                            "Yours": grades.get(subj, "—"),
                            "Status": "✅" if sp >= min_pt else "❌"
                        })
                    st.dataframe(pd.DataFrame(req_rows), hide_index=True, use_container_width=True)
            with c2:
                st.markdown(f"""
                <div style="text-align:center;padding:1.5rem 1rem;background:#0f2035;
                border-radius:12px;border:1px solid #1e3a5c">
                  <div style="font-size:2.5rem;font-weight:800;color:#60a5fa">{sc:.0f}<span style="font-size:1rem">%</span></div>
                  <div style="color:#64748b;font-size:.72rem;text-transform:uppercase;letter-spacing:.07em;margin:4px 0 8px">Match</div>
                  <span class="badge {bcls}">{lbl}</span><br><br>
                  <span class="badge b-blue">🎓 University</span><br>
                  <span style="color:#64748b;font-size:.78rem">{course.level}</span>
                </div>""", unsafe_allow_html=True)

# ── TVET Results ─────────────────────────────────────────────────────────────
if tvet_results:
    st.markdown(
        '<div style="font-size:1rem;font-weight:700;color:#fbbf24;'
        'border-left:3px solid #fbbf24;padding-left:.7rem;margin:1.5rem 0 .8rem 0">'
        '🔧 TVET – DIPLOMA & CERTIFICATE COURSES</div>', unsafe_allow_html=True
    )
    for i, (course, sc) in enumerate(tvet_results):
        lbl, bcls = badge(sc)
        with st.expander(
            f"**{course.name}** ({course.level}) — {sc:.0f}% match | {course.faculty} | {course.duration}",
            expanded=(i < 3)
        ):
            c1, c2 = st.columns([3, 1])
            with c1:
                st.markdown(f"**📖** {course.description}")
                st.markdown(f"**🏫 Institutions:** {', '.join(course.institutions[:3])}")
                st.markdown(f"**⏱️ Duration:** {course.duration}")
                st.markdown(f"**💼 Careers:** {', '.join(course.careers)}")
            with c2:
                st.markdown(f"""
                <div style="text-align:center;padding:1.5rem 1rem;background:#1c1a05;
                border-radius:12px;border:1px solid #3a3500">
                  <div style="font-size:2.5rem;font-weight:800;color:#fbbf24">{sc:.0f}<span style="font-size:1rem">%</span></div>
                  <div style="color:#64748b;font-size:.72rem;text-transform:uppercase;letter-spacing:.07em;margin:4px 0 8px">Match</div>
                  <span class="badge {bcls}">{lbl}</span><br><br>
                  <span class="badge b-yellow">🔧 TVET</span><br>
                  <span style="color:#64748b;font-size:.78rem">{course.level}</span>
                </div>""", unsafe_allow_html=True)

# ─── EXPORT ──────────────────────────────────────────────────────────────────
st.divider()
export_rows = []
for course, sc in results:
    export_rows.append({
        "Course": course.name,
        "Track": course.track,
        "Level": course.level,
        "Faculty": course.faculty,
        "Match (%)": sc,
        "Match Level": badge(sc)[0],
        "Duration": course.duration,
        "Institutions": " | ".join(course.institutions),
        "Careers": " | ".join(course.careers),
    })
csv_bytes = pd.DataFrame(export_rows).to_csv(index=False).encode()
st.download_button(
    "⬇️ Download All Matches as CSV",
    csv_bytes,
    f"kcse_matches_{mean_grade}.csv",
    "text/csv"
)

st.markdown(
    '<p style="color:#334155;font-size:.75rem;text-align:center;margin-top:1rem">'
    'For guidance only. Verify cutoffs with KUCCPS & individual institutions. '
    'TVET entry via TVETA-accredited institutions countrywide.'
    '</p>', unsafe_allow_html=True
)
