# Department and Course mapping for the SSSIS system

DEPARTMENTS_AND_COURSES = {
    "College of Arts & Sciences": [
        "ABCom - Bachelor of Arts in Communication (Masscom)",
        "ABEng - Bachelor of Arts in English",
        "BSM - Bachelor of Science in Mathematics",
        "BSP - Bachelor of Science in Psychology"
    ],
    "College of Business & Accountancy": [
        "ABA - Associate in Business Administration",
        "BSAIS - Bachelor of Science in Accounting Information System",
        "BSA - Bachelor of Science in Accountancy",
        "BSMA - Bachelor of Science in Management Accounting",
        "BSREM - Bachelor of Science in Real Estate Management",
        "BSIA - Bachelor of Science in Internal Auditing",
        "BSLM - Bachelor of Science in Legal Management",
        "BSBA - Bachelor of Science in Business Administration"
    ],
    "College of Computer Studies": [
        "ACT - Associate in Computer Technology",
        "BSCS - Bachelor of Science in Computer Science",
        "BSIT - Bachelor of Science in Information Technology",
        "BSIS - Bachelor of Science in Information System"
    ],
    "College of Teacher Education": [
        "BECEd - Bachelor in Early Childhood Education",
        "BELEMEd - Bachelor in Elementary Education",
        "BSEd - Bachelor in Secondary Education",
        "BTVTEd - Bachelor in Technical Vocational Teacher Education",
        "CPT - Certificate in Teaching Program"
    ],
    "College of Criminology & Administration": [
        "BSC - Bachelor of Science in Criminology",
        "BSISM - Bachelor of Science in Industrial Security Management",
        "BPA - Bachelor in Public Administration"
    ],
    "College of Engineering": [
        "BSCE - Bachelor of Science in Computer Engineering",
        "BSELE - Bachelor of Science in Electronics Engineering"
    ],
    "College of Health Sciences": [
        "BSMedTech - Bachelor of Science in Medical Technology",
        "BSN - Bachelor of Science in Nursing",
        "BSRadTech - Bachelor of Science in Radiologic Technology",
        "DHWA - Diploma in Health Care & Wellness Associate"
    ],
    "International School of Hospitality & Tourism Management": [
        "BSHM - Bachelor of Science in Hospitality Management",
        "BSTM - Bachelor of Science in Tourism Management",
        "DHRM1 - Diploma in Hotel & Restaurant Management-1",
        "DHRM2 - Diploma in Hotel & Restaurant Management-2"
    ],
    "Senior High Department": [
        "ACADEMIC-TRACK",
        "TECH-PRO-TRACK"
    ]
}

def get_departments():
    """Returns a list of all departments."""
    return list(DEPARTMENTS_AND_COURSES.keys())

def get_courses_by_department(department):
    """Returns a list of courses for a given department."""
    return DEPARTMENTS_AND_COURSES.get(department, [])

def get_all_departments_and_courses():
    """Returns the complete dictionary mapping departments to courses."""
    return DEPARTMENTS_AND_COURSES
