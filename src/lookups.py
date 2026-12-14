#src/lookups.py
#Cung cấp nhãn, quy tắc phân loại Job Title và thông tin quốc gia.
"""Lookup tables used by the data-preparation pipeline.

Keeping every mapping here (instead of hard-coding it inside the pipeline)
makes each cleaning decision visible, reviewable in a pull request, and
easy to change without touching the logic.
"""

# --- Code -> label maps (codes follow the Kaggle dataset convention) --------
EXPERIENCE_LABELS = {"EN": "Entry", "MI": "Mid", "SE": "Senior", "EX": "Executive"}
EXPERIENCE_ORDER = ["Entry", "Mid", "Senior", "Executive"]

EMPLOYMENT_LABELS = {"FT": "Full-time", "PT": "Part-time", "CT": "Contract", "FL": "Freelance"}

COMPANY_SIZE_LABELS = {"S": "Small", "M": "Medium", "L": "Large"}
COMPANY_SIZE_ORDER = ["Small", "Medium", "Large"]

REMOTE_LABELS = {0: "On-site", 50: "Hybrid", 100: "Remote"}
REMOTE_ORDER = ["On-site", "Hybrid", "Remote"]

# --- Job-title cleaning and role families ----------------------------------
# The raw file has ~350 distinct titles, so families are assigned by ORDERED
# keyword rules (first match wins) instead of a hand-made dictionary.
# Order matters: e.g. "Head of AI" must hit Management before ML / AI.
import re

TITLE_FIXES = {
    "Data Analist": "Data Analyst",     # sửa lỗi chính tả có trong file gốc
}

#QUAN TRỌNG, các quy tắc phân loại Job Title được đặt theo thứ tự ưu tiên, vì các tiêu đề có thể khớp với nhiều quy tắc. Quy tắc đầu tiên khớp sẽ được áp dụng.
ROLE_RULES = [
    ("Management", r"manager|director|head of|chief|\bvp\b|vice president|product owner|\blead$"),
    ("ML / AI", r"machine learning|\bml\b|\bai\b|artificial intelligence|\bnlp\b|computer vision|"
                r"machine vision|deep learning|\bllm\b|genai|mlops|prompt engineer|conversational ai|"
                r"chatbot|research scientist|research engineer|applied scientist|applied research"),
    ("Data Engineer", r"data engineer|\betl\b|\belt\b|data pipeline|data architect|"
                      r"big data (engineer|developer|architect)|data platform|data infrastructure|"
                      r"data integrat|dataops|data devops|databricks|data modeler|data developer|"
                      r"database|azure data|aws data|cloud data|scala spark"),
    ("Data Management", r"governance|data quality|master data|data management|data integrity|"
                        r"data operations|data strateg|data specialist|data consultant|data archivist|"
                        r"data steward"),
    ("Data Scientist", r"data scien|decision scientist|statistician|statistical programmer"),
    ("Data Analyst", r"analyst|analist|analytics|analysis|business intelligence|\bbi\b|power bi|tableau|"
                     r"visuali[sz]ation|reporting|data reporter|insight"),
    ("Software / IT Engineering", r"engineer|developer|architect|devops|programmer|administrator|"
                                  r"\bsre\b|technician|technical|member of technical staff"),
]
ROLE_FAMILIES = [fam for fam, _ in ROLE_RULES] + ["Other"]
_COMPILED = [(fam, re.compile(rx)) for fam, rx in ROLE_RULES]


def clean_title(title: str) -> str:
    """Loại bỏ các khoảng trống thừa và áp dụng các sửa đổi lỗi chính tả."""
    t = " ".join(str(title).split())
    return TITLE_FIXES.get(t, t)


def classify_role(title: str) -> str:
    """Trả về nhóm vai trò của một tiêu đề công việc (cleaned); 'Other' nếu không có quy tắc nào khớp."""
    t = title.lower()
    for fam, rx in _COMPILED:
        if rx.search(t):
            return fam
    return "Other"


# --- ISO-3166 alpha-2 -> (country name, ISO alpha-3, region) -----------------
# alpha-3 is what Plotly choropleth maps expect. Region is a coarse continent
# label for filters. Transcontinental countries are assigned to one region.
# Mỗi bạn ánh xạ theo (country name, ISO-3, region)
COUNTRIES = {
    "AE": ("United Arab Emirates", "ARE", "Asia"),
    "AR": ("Argentina", "ARG", "South America"),
    "AS": ("American Samoa", "ASM", "Oceania"),
    "AT": ("Austria", "AUT", "Europe"),
    "AU": ("Australia", "AUS", "Oceania"),
    "BE": ("Belgium", "BEL", "Europe"),
    "BG": ("Bulgaria", "BGR", "Europe"),
    "BO": ("Bolivia", "BOL", "South America"),
    "BR": ("Brazil", "BRA", "South America"),
    "CA": ("Canada", "CAN", "North America"),
    "CH": ("Switzerland", "CHE", "Europe"),
    "CL": ("Chile", "CHL", "South America"),
    "CN": ("China", "CHN", "Asia"),
    "CO": ("Colombia", "COL", "South America"),
    "CZ": ("Czechia", "CZE", "Europe"),
    "DE": ("Germany", "DEU", "Europe"),
    "DK": ("Denmark", "DNK", "Europe"),
    "DZ": ("Algeria", "DZA", "Africa"),
    "EE": ("Estonia", "EST", "Europe"),
    "ES": ("Spain", "ESP", "Europe"),
    "FR": ("France", "FRA", "Europe"),
    "GB": ("United Kingdom", "GBR", "Europe"),
    "GR": ("Greece", "GRC", "Europe"),
    "HK": ("Hong Kong", "HKG", "Asia"),
    "HN": ("Honduras", "HND", "North America"),
    "HR": ("Croatia", "HRV", "Europe"),
    "HU": ("Hungary", "HUN", "Europe"),
    "IE": ("Ireland", "IRL", "Europe"),
    "IL": ("Israel", "ISR", "Asia"),
    "IN": ("India", "IND", "Asia"),
    "IQ": ("Iraq", "IRQ", "Asia"),
    "IR": ("Iran", "IRN", "Asia"),
    "IT": ("Italy", "ITA", "Europe"),
    "JE": ("Jersey", "JEY", "Europe"),
    "JP": ("Japan", "JPN", "Asia"),
    "KE": ("Kenya", "KEN", "Africa"),
    "LU": ("Luxembourg", "LUX", "Europe"),
    "MD": ("Moldova", "MDA", "Europe"),
    "MT": ("Malta", "MLT", "Europe"),
    "MX": ("Mexico", "MEX", "North America"),
    "MY": ("Malaysia", "MYS", "Asia"),
    "NG": ("Nigeria", "NGA", "Africa"),
    "NL": ("Netherlands", "NLD", "Europe"),
    "NZ": ("New Zealand", "NZL", "Oceania"),
    "PH": ("Philippines", "PHL", "Asia"),
    "PK": ("Pakistan", "PAK", "Asia"),
    "PL": ("Poland", "POL", "Europe"),
    "PR": ("Puerto Rico", "PRI", "North America"),
    "PT": ("Portugal", "PRT", "Europe"),
    "RO": ("Romania", "ROU", "Europe"),
    "RS": ("Serbia", "SRB", "Europe"),
    "RU": ("Russia", "RUS", "Europe"),
    "SG": ("Singapore", "SGP", "Asia"),
    "SI": ("Slovenia", "SVN", "Europe"),
    "TN": ("Tunisia", "TUN", "Africa"),
    "TR": ("Turkey", "TUR", "Asia"),
    "UA": ("Ukraine", "UKR", "Europe"),
    "US": ("United States", "USA", "North America"),
    "VN": ("Vietnam", "VNM", "Asia"),
    "AD": ("Andorra", "AND", "Europe"),
    "AM": ("Armenia", "ARM", "Asia"),
    "BA": ("Bosnia and Herzegovina", "BIH", "Europe"),
    "BM": ("Bermuda", "BMU", "North America"),
    "BS": ("Bahamas", "BHS", "North America"),
    "CD": ("DR Congo", "COD", "Africa"),
    "CF": ("Central African Republic", "CAF", "Africa"),
    "CR": ("Costa Rica", "CRI", "North America"),
    "CY": ("Cyprus", "CYP", "Europe"),
    "DO": ("Dominican Republic", "DOM", "North America"),
    "EC": ("Ecuador", "ECU", "South America"),
    "EG": ("Egypt", "EGY", "Africa"),
    "FI": ("Finland", "FIN", "Europe"),
    "GE": ("Georgia", "GEO", "Asia"),
    "GH": ("Ghana", "GHA", "Africa"),
    "GI": ("Gibraltar", "GIB", "Europe"),
    "ID": ("Indonesia", "IDN", "Asia"),
    "JM": ("Jamaica", "JAM", "North America"),
    "JO": ("Jordan", "JOR", "Asia"),
    "KR": ("South Korea", "KOR", "Asia"),
    "KW": ("Kuwait", "KWT", "Asia"),
    "LB": ("Lebanon", "LBN", "Asia"),
    "LT": ("Lithuania", "LTU", "Europe"),
    "LV": ("Latvia", "LVA", "Europe"),
    "MU": ("Mauritius", "MUS", "Africa"),
    "NO": ("Norway", "NOR", "Europe"),
    "OM": ("Oman", "OMN", "Asia"),
    "PE": ("Peru", "PER", "South America"),
    "QA": ("Qatar", "QAT", "Asia"),
    "RW": ("Rwanda", "RWA", "Africa"),
    "SA": ("Saudi Arabia", "SAU", "Asia"),
    "SE": ("Sweden", "SWE", "Europe"),
    "SK": ("Slovakia", "SVK", "Europe"),
    "SV": ("El Salvador", "SLV", "North America"),
    "TH": ("Thailand", "THA", "Asia"),
    "TW": ("Taiwan", "TWN", "Asia"),
    "UG": ("Uganda", "UGA", "Africa"),
    "UZ": ("Uzbekistan", "UZB", "Asia"),
    "VE": ("Venezuela", "VEN", "South America"),
    "XK": ("Kosovo", "XKX", "Europe"),   # not an official ISO code; may not render on some map libraries
    "ZA": ("South Africa", "ZAF", "Africa"),
    "ZM": ("Zambia", "ZMB", "Africa"),
}
