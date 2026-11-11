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

# --- Job-title taxonomy: 50 raw titles -> 6 role families -------------------
# Editable on purpose. The pipeline asserts that every raw title is mapped.
ROLE_FAMILY = {
    # Data Scientist
    "Data Scientist": "Data Scientist",
    "Applied Data Scientist": "Data Scientist",
    "Lead Data Scientist": "Data Scientist",
    "Principal Data Scientist": "Data Scientist",
    "Staff Data Scientist": "Data Scientist",
    "Data Science Engineer": "Data Scientist",
    "Data Science Consultant": "Data Scientist",
    # Data Analyst
    "Data Analyst": "Data Analyst",
    "BI Data Analyst": "Data Analyst",
    "Business Data Analyst": "Data Analyst",
    "Finance Data Analyst": "Data Analyst",
    "Financial Data Analyst": "Data Analyst",
    "Lead Data Analyst": "Data Analyst",
    "Marketing Data Analyst": "Data Analyst",
    "Principal Data Analyst": "Data Analyst",
    "Product Data Analyst": "Data Analyst",
    "Data Analytics Engineer": "Data Analyst",
    "Analytics Engineer": "Data Analyst",
    # Data Engineer / Architect
    "Data Engineer": "Data Engineer",
    "Big Data Engineer": "Data Engineer",
    "Cloud Data Engineer": "Data Engineer",
    "ETL Developer": "Data Engineer",
    "Lead Data Engineer": "Data Engineer",
    "Principal Data Engineer": "Data Engineer",
    "Data Architect": "Data Engineer",
    "Big Data Architect": "Data Engineer",
    # Machine Learning / AI / Research
    "Machine Learning Engineer": "ML / AI",
    "ML Engineer": "ML / AI",
    "Lead Machine Learning Engineer": "ML / AI",
    "Machine Learning Developer": "ML / AI",
    "Machine Learning Infrastructure Engineer": "ML / AI",
    "Machine Learning Scientist": "ML / AI",
    "Applied Machine Learning Scientist": "ML / AI",
    "AI Scientist": "ML / AI",
    "NLP Engineer": "ML / AI",
    "Computer Vision Engineer": "ML / AI",
    "Computer Vision Software Engineer": "ML / AI",
    "3D Computer Vision Researcher": "ML / AI",
    "Research Scientist": "ML / AI",
    # Management / Leadership
    "Data Science Manager": "Management",
    "Data Analytics Manager": "Management",
    "Data Engineering Manager": "Management",
    "Machine Learning Manager": "Management",
    "Director of Data Engineering": "Management",
    "Director of Data Science": "Management",
    "Head of Data": "Management",
    "Head of Data Science": "Management",
    "Head of Machine Learning": "Management",
    "Data Analytics Lead": "Management",
    # Unclassifiable
    "Data Specialist": "Other",
}

# --- ISO-3166 alpha-2 -> (country name, ISO alpha-3, region) -----------------
# alpha-3 is what Plotly choropleth maps expect. Region is a coarse continent
# label for filters. Transcontinental countries are assigned to one region.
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
}
