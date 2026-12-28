"""Tamil Nadu ADW Scholarship Catalog & Official Document Correction Guidance."""

SCHOLARSHIPS = [
    {
        "slug": "postmatric",
        "title": "Post-Matric Scholarship Scheme",
        "title_ta": "போஸ்ட் மெட்ரிக் கல்வி உதவித் தொகை திட்டம்",
        "amount": "Fees + academic allowance up to ₹13,500/yr",
        "amount_ta": "கட்டணம் + ஆண்டுக்கு ₹13,500 வரை கல்விப்படி",
        "info_url": "https://tnadw.tn.gov.in/scholarships/postmatric",
        "portal_name": "Postmatric Scholarship Portal (UMIS)",
        "portal_name_ta": "போஸ்ட் மெட்ரிக் கல்வி உதவித்தொகை போர்ட்டல் (UMIS)",
        "portal_url": "https://umisdashboard.tnega.org/",
        "eligibility": [
            "Students belonging to SC / ST / SCC communities pursuing post-matriculation (Class 11, 12, UG, PG, Diploma, Professional) courses in recognized institutions.",
            "Annual family income must not exceed ₹2,50,000 from all sources.",
            "Applicant must hold a valid Aadhaar-seeded bank account in their own name.",
            "Minimum 75% attendance is generally required by the institution for renewal.",
        ],
        "eligibility_ta": [
            "அங்கீகரிக்கப்பட்ட கல்வி நிறுவனங்களில் 11, 12-ஆம் வகுப்பு, இளங்கலை, முதுகலை, டிப்ளமோ அல்லது தொழிற்படிப்பு பயிலும் ஆதி திராவிடர் / பழங்குடியினர் / மதம் மாறிய கிறிஸ்தவ மாணவர்கள்.",
            "குடும்ப ஆண்டு வருமானம் ₹2,50,000-க்குள் இருக்க வேண்டும்.",
            "விண்ணப்பதாரர் பெயரில் ஆதார் இணைக்கப்பட்ட வங்கிக் கணக்கு இருக்க வேண்டும்.",
        ],
        "instructions": [
            "Ensure your name and date of birth match across Aadhaar, Community Certificate, Income Certificate, and Bank Passbook.",
            "Scan all original certificates clearly in color (no glare, shadows, or cropped borders).",
            "Upload your documents in the Govt Document Scanner below to detect mismatches before submitting on the UMIS portal.",
            "Keep your application reference number after submitting through your college nodal officer.",
        ],
        "required_docs": [
            {"type": "aadhaar", "name": "Aadhaar Card", "name_ta": "ஆதார் அட்டை", "format": "PDF / JPG / PNG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "community_certificate", "name": "Community Certificate", "name_ta": "சாதிச் சான்றிதழ்", "format": "PDF / JPG / PNG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "income_certificate", "name": "Income Certificate (Valid)", "name_ta": "வருமானச் சான்றிதழ்", "format": "PDF / JPG / PNG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "bank_passbook", "name": "Bank Passbook Front Page", "name_ta": "வங்கி கணக்குப் புத்தகம்", "format": "PDF / JPG / PNG", "max_size": "100 KB – 1 MB", "mandatory": True},
            {"type": "marksheet", "name": "Previous Exam Marksheet", "name_ta": "முந்தைய தேர்வு மதிப்பெண் சான்றிதழ்", "format": "PDF / JPG / PNG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "photo", "name": "Passport Size Photograph", "name_ta": "பாஸ்போர்ட் அளவு புகைப்படம்", "format": "JPG / PNG", "max_size": "20 KB – 100 KB", "mandatory": True},
        ],
    },
    {
        "slug": "prematric",
        "title": "Pre-Matric Scholarship Scheme",
        "title_ta": "ப்ரி மெட்ரிக் கல்வி உதவித்தொகைத் திட்டம்",
        "amount": "Up to ₹8,000 / year (Hosteller)",
        "amount_ta": "ஆண்டுக்கு ₹8,000 வரை (விடுதி மாணாக்கர்)",
        "info_url": "https://tnadw.tn.gov.in/scholarships/prematric",
        "portal_name": "Postmatric / Pre-Matric Scholarship Portal (UMIS)",
        "portal_name_ta": "UMIS கல்வி உதவித்தொகை போர்ட்டல்",
        "portal_url": "https://umisdashboard.tnega.org/",
        "eligibility": [
            "SC / ST students studying in Classes 9 and 10 in government or recognized schools in Tamil Nadu.",
            "Annual family income limit of ₹2,50,000.",
            "Student must not be receiving any other central/state pre-matric scholarship.",
        ],
        "eligibility_ta": [
            "தமிழ்நாட்டில் உள்ள அரசு அல்லது அங்கீகரிக்கப்பட்ட பள்ளிகளில் 9 மற்றும் 10-ஆம் வகுப்பு பயிலும் ஆதி திராவிடர் / பழங்குடியினர் மாணவர்கள்.",
            "குடும்ப ஆண்டு வருமானம் ₹2,50,000-க்குள் இருக்க வேண்டும்.",
        ],
        "instructions": [
            "Verify EMIS ID and school bonafide details before uploading.",
            "Check that parent/guardian income certificate is within the valid period.",
            "Use the Govt Document Scanner below to verify all certificates before applying.",
        ],
        "required_docs": [
            {"type": "aadhaar", "name": "Student Aadhaar Card", "name_ta": "மாணவர் ஆதார் அட்டை", "format": "PDF / JPG / PNG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "community_certificate", "name": "Community Certificate", "name_ta": "சாதிச் சான்றிதழ்", "format": "PDF / JPG / PNG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "income_certificate", "name": "Income Certificate", "name_ta": "வருமானச் சான்றிதழ்", "format": "PDF / JPG / PNG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "bank_passbook", "name": "Student / Joint Bank Passbook", "name_ta": "வங்கி கணக்குப் புத்தகம்", "format": "PDF / JPG / PNG", "max_size": "100 KB – 1 MB", "mandatory": True},
            {"type": "photo", "name": "Passport Size Photograph", "name_ta": "பாஸ்போர்ட் அளவு புகைப்படம்", "format": "JPG / PNG", "max_size": "20 KB – 100 KB", "mandatory": True},
        ],
    },
    {
        "slug": "higher-education-special",
        "title": "Higher Education Special Scholarship",
        "title_ta": "உயர்கல்வி சிறப்பு உதவித்தொகை",
        "amount": "₹7,500 – ₹8,000 / year",
        "amount_ta": "ஆண்டுக்கு ₹7,500 – ₹8,000",
        "info_url": "https://tnadw.tn.gov.in/scholarships/higher-education-special",
        "portal_name": "Postmatric Scholarship Portal (UMIS)",
        "portal_name_ta": "UMIS கல்வி உதவித்தொகை போர்ட்டல்",
        "portal_url": "https://umisdashboard.tnega.org/",
        "eligibility": [
            "SC / ST / SCC students staying in recognized college hostels and pursuing UG / PG / Professional degrees.",
            "Annual parental income within ₹2,50,000.",
            "Applicant must be enrolled as a hosteller verified by the institution.",
        ],
        "eligibility_ta": [
            "அங்கீகரிக்கப்பட்ட கல்லூரி விடுதிகளில் தங்கி இளங்கலை / முதுகலை / தொழிற்படிப்பு பயிலும் SC / ST / SCC மாணவர்கள்.",
            "குடும்ப ஆண்டு வருமானம் ₹2,50,000-க்குள் இருக்க வேண்டும்.",
        ],
        "instructions": [
            "Obtain a hostel residence certificate signed by the warden/principal.",
            "Verify name consistency across Aadhaar, Community, Income, and Bank documents.",
        ],
        "required_docs": [
            {"type": "aadhaar", "name": "Aadhaar Card", "name_ta": "ஆதார் அட்டை", "format": "PDF / JPG / PNG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "community_certificate", "name": "Community Certificate", "name_ta": "சாதிச் சான்றிதழ்", "format": "PDF / JPG / PNG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "income_certificate", "name": "Income Certificate", "name_ta": "வருமானச் சான்றிதழ்", "format": "PDF / JPG / PNG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "bank_passbook", "name": "Bank Passbook", "name_ta": "வங்கி கணக்குப் புத்தகம்", "format": "PDF / JPG / PNG", "max_size": "100 KB – 1 MB", "mandatory": True},
            {"type": "photo", "name": "Passport Size Photograph", "name_ta": "பாஸ்போர்ட் அளவு புகைப்படம்", "format": "JPG / PNG", "max_size": "20 KB – 100 KB", "mandatory": True},
        ],
    },
    {
        "slug": "overseas",
        "title": "Overseas Scholarship Scheme",
        "title_ta": "வெளிநாட்டு உயர்கல்வி உதவித்தொகை திட்டம்",
        "amount": "Up to ₹36 Lakh / year",
        "amount_ta": "ஆண்டுக்கு ₹36 லட்சம் வரை",
        "info_url": "https://tnadw.tn.gov.in/scholarships/overseas",
        "portal_name": "Overseas Scholarship Portal",
        "portal_name_ta": "வெளிநாட்டு உதவித்தொகை போர்ட்டல்",
        "portal_url": "https://tnadwscholarship.in/",
        "eligibility": [
            "Native of Tamil Nadu belonging to SC / ST / SCC community.",
            "Secured unconditional admission to a top-ranked foreign university (QS Top 1000) for Master's or PhD.",
            "Annual family income must not exceed ₹8,00,000.",
            "Minimum 60% marks in the qualifying degree.",
        ],
        "eligibility_ta": [
            "தமிழ்நாட்டைச் சேர்ந்த SC / ST / SCC சமூகத்தினர்.",
            "உலகின் முன்னணி பல்கலைக்கழகங்களில் (QS Top 1000) முதுகலை அல்லது முனைவர் பட்டப்படிப்பு சேர்க்கை பெற்றிருக்க வேண்டும்.",
            "குடும்ப ஆண்டு வருமானம் ₹8,00,000-க்குள் இருக்க வேண்டும்.",
        ],
        "instructions": [
            "Keep your passport, unconditional offer letter, fee structure, and income certificate ready in PDF format.",
            "Cross-check applicant name spelling across Passport, Aadhaar, and Degree Certificate.",
        ],
        "required_docs": [
            {"type": "aadhaar", "name": "Aadhaar Card & Passport", "name_ta": "ஆதார் அட்டை & பாஸ்போர்ட்", "format": "PDF", "max_size": "500 KB – 2 MB", "mandatory": True},
            {"type": "community_certificate", "name": "Community Certificate", "name_ta": "சாதிச் சான்றிதழ்", "format": "PDF", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "income_certificate", "name": "Income Certificate", "name_ta": "வருமானச் சான்றிதழ்", "format": "PDF", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "nativity_certificate", "name": "Nativity Certificate", "name_ta": "இருப்பிடச் சான்றிதழ்", "format": "PDF", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "marksheet", "name": "Degree Marksheets & Offer Letter", "name_ta": "பட்ட மதிப்பெண் & சேர்க்கை கடிதம்", "format": "PDF", "max_size": "500 KB – 5 MB", "mandatory": True},
        ],
    },
    {
        "slug": "phd",
        "title": "Incentive for Full Time PhD Scholars",
        "title_ta": "முழுநேர முனைவர் பட்டப்படிப்பு ஊக்கத்தொகை திட்டம்",
        "amount": "₹1,00,000 / year",
        "amount_ta": "ஆண்டுக்கு ₹1,00,000",
        "info_url": "https://tnadw.tn.gov.in/scholarships/phd",
        "portal_name": "PhD Scholarship Portal",
        "portal_name_ta": "முனைவர் பட்டப்படிப்பு ஊக்கத்தொகை (PhD) போர்ட்டல்",
        "portal_url": "https://adwphdscholarship.in/",
        "eligibility": [
            "SC / ST / SCC scholars registered for full-time PhD in recognized universities/colleges in Tamil Nadu.",
            "Family annual income within ₹8,00,000.",
            "Should not be employed full-time or receiving equivalent fellowship.",
        ],
        "eligibility_ta": [
            "தமிழ்நாட்டில் உள்ள அங்கீகரிக்கப்பட்ட பல்கலைக்கழகங்களில் முழுநேர முனைவர் பட்டப்படிப்பு (PhD) பதிவு செய்த SC / ST / SCC மாணவர்கள்.",
            "குடும்ப ஆண்டு வருமானம் ₹8,00,000-க்குள் இருக்க வேண்டும்.",
        ],
        "instructions": [
            "Upload PhD registration order signed by the Registrar / Research Guide.",
            "Run document verification below to verify name and community certificate consistency.",
        ],
        "required_docs": [
            {"type": "aadhaar", "name": "Aadhaar Card", "name_ta": "ஆதார் அட்டை", "format": "PDF / JPG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "community_certificate", "name": "Community Certificate", "name_ta": "சாதிச் சான்றிதழ்", "format": "PDF / JPG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "income_certificate", "name": "Income Certificate", "name_ta": "வருமானச் சான்றிதழ்", "format": "PDF / JPG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "bank_passbook", "name": "Bank Passbook", "name_ta": "வங்கி கணக்குப் புத்தகம்", "format": "PDF / JPG", "max_size": "100 KB – 1 MB", "mandatory": True},
        ],
    },
    {
        "slug": "state-special-postmatric",
        "title": "State Special Post-Matric Scholarship Scheme",
        "title_ta": "மாநில அரசின் சிறப்பு போஸ்ட் மெட்ரிக் உதவித் தொகை திட்டம்",
        "amount": "Equivalent to Union Post-Matric Scholarship",
        "amount_ta": "ஒன்றிய போஸ்ட் மெட்ரிக் உதவித்தொகைக்கு இணையானது",
        "info_url": "https://tnadw.tn.gov.in/scholarships/state-special-postmatric",
        "portal_name": "Postmatric Scholarship Portal (UMIS)",
        "portal_name_ta": "போஸ்ட் மெட்ரிக் கல்வி உதவித்தொகை போர்ட்டல்",
        "portal_url": "https://umisdashboard.tnega.org/",
        "eligibility": [
            "SC / ST / SCC students covered under special state post-matric provisions.",
            "Studying in recognized institutions in Tamil Nadu.",
            "Annual family income within prescribed state limits.",
        ],
        "eligibility_ta": [
            "தமிழ்நாடு அரசின் சிறப்பு போஸ்ட் மெட்ரிக் திட்ட விதிகளுக்கு உட்பட்ட SC / ST / SCC மாணவர்கள்.",
        ],
        "instructions": [
            "Ensure all e-Sevai certificates have valid digital QR/reference numbers.",
            "Verify name and DOB consistency using the Govt Document Scanner below.",
        ],
        "required_docs": [
            {"type": "aadhaar", "name": "Aadhaar Card", "name_ta": "ஆதார் அட்டை", "format": "PDF / JPG / PNG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "community_certificate", "name": "Community Certificate", "name_ta": "சாதிச் சான்றிதழ்", "format": "PDF / JPG / PNG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "income_certificate", "name": "Income Certificate", "name_ta": "வருமானச் சான்றிதழ்", "format": "PDF / JPG / PNG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "bank_passbook", "name": "Bank Passbook", "name_ta": "வங்கி கணக்குப் புத்தகம்", "format": "PDF / JPG / PNG", "max_size": "100 KB – 1 MB", "mandatory": True},
        ],
    },
    {
        "slug": "law-internship",
        "title": "Internship Stipend for Law College Final Year Students",
        "title_ta": "சட்டக் கல்லூரி இறுதி ஆண்டு மாணாக்கர்களுக்கான உட்பயிற்சி உதவித் தொகை திட்டம்",
        "amount": "₹10,000 / year",
        "amount_ta": "ஆண்டுக்கு ₹10,000",
        "info_url": "https://tnadw.tn.gov.in/scholarships/law-internship",
        "portal_name": "Postmatric Scholarship Portal (UMIS)",
        "portal_name_ta": "UMIS கல்வி உதவித்தொகை போர்ட்டல்",
        "portal_url": "https://umisdashboard.tnega.org/",
        "eligibility": [
            "SC / ST / SCC final year students enrolled in recognized law colleges in Tamil Nadu.",
            "Must submit internship confirmation letter from a senior advocate / legal firm.",
        ],
        "eligibility_ta": [
            "தமிழ்நாட்டில் உள்ள அங்கீகரிக்கப்பட்ட சட்டக் கல்லூரிகளில் இறுதி ஆண்டு பயிலும் SC / ST / SCC மாணவர்கள்.",
        ],
        "instructions": [
            "Keep your law college bonafide certificate and internship confirmation letter ready.",
            "Use the Govt Document Scanner below to verify all certificates before submission.",
        ],
        "required_docs": [
            {"type": "aadhaar", "name": "Aadhaar Card", "name_ta": "ஆதார் அட்டை", "format": "PDF / JPG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "community_certificate", "name": "Community Certificate", "name_ta": "சாதிச் சான்றிதழ்", "format": "PDF / JPG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "bank_passbook", "name": "Bank Passbook", "name_ta": "வங்கி கணக்குப் புத்தகம்", "format": "PDF / JPG", "max_size": "100 KB – 1 MB", "mandatory": True},
        ],
    },
    {
        "slug": "girl-child-incentive",
        "title": "Special Incentive Scheme for Girl Students",
        "title_ta": "பெண் கல்வி சிறப்பு ஊக்கத்தொகை திட்டம்",
        "amount": "Annual incentive amount",
        "amount_ta": "ஆண்டு ஊக்கத்தொகை",
        "info_url": "https://tnadw.tn.gov.in/scholarships/girl-child-incentive",
        "portal_name": "Postmatric Scholarship Portal (UMIS)",
        "portal_name_ta": "UMIS கல்வி உதவித்தொகை போர்ட்டல்",
        "portal_url": "https://umisdashboard.tnega.org/",
        "eligibility": [
            "SC / ST girl students enrolled in eligible school classes (Classes 3 to 6 as per scheme guidelines).",
            "Must be studying in government or government-aided schools in Tamil Nadu.",
        ],
        "eligibility_ta": [
            "அரசு மற்றும் அரசு உதவி பெறும் பள்ளிகளில் பயிலும் SC / ST மாணவியர்.",
        ],
        "instructions": [
            "Confirm EMIS record and student/parent bank account Aadhaar seeding.",
            "Check document readability using the Govt Document Scanner below.",
        ],
        "required_docs": [
            {"type": "aadhaar", "name": "Student Aadhaar Card", "name_ta": "மாணவி ஆதார் அட்டை", "format": "PDF / JPG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "community_certificate", "name": "Community Certificate", "name_ta": "சாதிச் சான்றிதழ்", "format": "PDF / JPG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "bank_passbook", "name": "Bank Passbook", "name_ta": "வங்கி கணக்குப் புத்தகம்", "format": "PDF / JPG", "max_size": "100 KB – 1 MB", "mandatory": True},
        ],
    },
    {
        "slug": "skill-voucher",
        "title": "Skill Voucher Scheme",
        "title_ta": "உயர்திறன் ஊக்கத் தொகை திட்டம்",
        "amount": "₹12,000 – ₹25,000 (one-time)",
        "amount_ta": "₹12,000 – ₹25,000 (ஒருமுறை)",
        "info_url": "https://tnadw.tn.gov.in/scholarships/skill-voucher",
        "portal_name": "Postmatric Scholarship Portal (UMIS)",
        "portal_name_ta": "UMIS கல்வி உதவித்தொகை போர்ட்டல்",
        "portal_url": "https://umisdashboard.tnega.org/",
        "eligibility": [
            "Eligible SC / ST / SCC youth enrolling in approved skill development and certification programs.",
            "Valid community certificate and Aadhaar-linked bank account required.",
        ],
        "eligibility_ta": [
            "அங்கீகரிக்கப்பட்ட திறன் மேம்பாட்டுப் பயிற்சிகளில் சேரும் தகுதியுள்ள SC / ST / SCC இளைஞர்கள்.",
        ],
        "instructions": [
            "Keep training center enrollment proof ready alongside standard ID and community certificates.",
            "Verify your documents using the Govt Document Scanner before applying.",
        ],
        "required_docs": [
            {"type": "aadhaar", "name": "Aadhaar Card", "name_ta": "ஆதார் அட்டை", "format": "PDF / JPG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "community_certificate", "name": "Community Certificate", "name_ta": "சாதிச் சான்றிதழ்", "format": "PDF / JPG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "income_certificate", "name": "Income Certificate", "name_ta": "வருமானச் சான்றிதழ்", "format": "PDF / JPG", "max_size": "200 KB – 2 MB", "mandatory": True},
            {"type": "bank_passbook", "name": "Bank Passbook", "name_ta": "வங்கி கணக்குப் புத்தகம்", "format": "PDF / JPG", "max_size": "100 KB – 1 MB", "mandatory": True},
        ],
    },
]

# Tag existing 9 ADW schemes & assign indicative annual application windows
_SCHEDULE = {
    "postmatric": ("01 Jul", "31 Oct"),
    "prematric": ("01 Jul", "30 Sep"),
    "higher-education-special": ("01 Aug", "30 Nov"),
    "overseas": ("01 Jun", "31 Aug"),
    "phd": ("01 Aug", "31 Oct"),
    "state-special-postmatric": ("01 Jul", "31 Oct"),
    "law-internship": ("01 Sep", "30 Nov"),
    "girl-child-incentive": ("01 Jul", "30 Sep"),
    "skill-voucher": ("01 Aug", "31 Dec"),
    "bc-mbc-postmatric": ("01 Jul", "31 Oct"),
    "bc-mbc-free-education": ("01 Jul", "31 Oct"),
    "minority-postmatric": ("01 Aug", "31 Oct"),
    "nsp-csss": ("01 Aug", "31 Oct"),
    "nsp-pragati": ("01 Aug", "31 Oct"),
    "nsp-nmms": ("01 Aug", "30 Sep"),
    "sbi-asha": ("01 Aug", "30 Nov"),
    "hdfc-parivartan": ("01 Jul", "31 Dec"),
    "reliance-foundation": ("01 Aug", "15 Oct"),
    "tata-capital-pankh": ("01 Jul", "30 Nov"),
}

for _s in SCHOLARSHIPS:
    _s.setdefault("category", "TN State (ADW)")
    _st, _en = _SCHEDULE.get(_s["slug"], ("01 Jul", "31 Oct"))
    _s.setdefault("start_date", f"{_st} 2026")
    _s.setdefault("end_date", f"{_en} 2026")

# Additional State (BC/MBC/DNC & Minorities), Central Govt & Private / Bank CSR schemes
_STD_DOCS = [
    {"type": "aadhaar", "name": "Aadhaar Card", "name_ta": "ஆதார் அட்டை", "format": "PDF / JPG / PNG", "max_size": "200 KB – 2 MB", "mandatory": True},
    {"type": "community_certificate", "name": "Community Certificate", "name_ta": "சாதிச் சான்றிதழ்", "format": "PDF / JPG / PNG", "max_size": "200 KB – 2 MB", "mandatory": True},
    {"type": "income_certificate", "name": "Income Certificate", "name_ta": "வருமானச் சான்றிதழ்", "format": "PDF / JPG / PNG", "max_size": "200 KB – 2 MB", "mandatory": True},
    {"type": "bank_passbook", "name": "Bank Passbook Front Page", "name_ta": "வங்கி கணக்குப் புத்தகம்", "format": "PDF / JPG / PNG", "max_size": "100 KB – 1 MB", "mandatory": True},
    {"type": "marksheet", "name": "Latest Marksheet", "name_ta": "மதிப்பெண் சான்றிதழ்", "format": "PDF / JPG / PNG", "max_size": "200 KB – 2 MB", "mandatory": True},
]

SCHOLARSHIPS.extend([
    {
        "slug": "bc-mbc-postmatric",
        "category": "TN BC/MBC/DNC",
        "title": "TN BC / MBC / DNC Post-Matric Scholarship",
        "title_ta": "பிற்படுத்தப்பட்டோர் / மிகவும் பிற்படுத்தப்பட்டோர் போஸ்ட் மெட்ரிக் உதவித்தொகை",
        "amount": "Tuition, exam fees & maintenance allowance",
        "amount_ta": "கல்விக் கட்டணம் & பராமரிப்புத் தொகை",
        "info_url": "https://bcmbcmw.tn.gov.in/welfschemes.htm",
        "portal_name": "TN BC/MBC Welfare Portal",
        "portal_name_ta": "தமிழ்நாடு பிற்படுத்தப்பட்டோர் நல போர்ட்டல்",
        "portal_url": "https://bcmbcmw.tn.gov.in/",
        "eligibility": [
            "Students belonging to BC / MBC / DNC communities studying in recognized institutions in Tamil Nadu.",
            "Studying Class 11, 12, UG, PG, Diploma, or professional courses.",
            "Annual family income must not exceed ₹2,50,000.",
        ],
        "eligibility_ta": [
            "BC / MBC / DNC சமூகத்தைச் சேர்ந்த 11, 12, UG, PG, டிப்ளமோ அல்லது தொழிற்படிப்பு மாணவர்கள்.",
            "குடும்ப ஆண்டு வருமானம் ₹2,50,000-க்குள் இருக்க வேண்டும்.",
        ],
        "instructions": [
            "Verify community certificate and income certificate issued through TN e-Sevai.",
            "Submit through your college/school scholarship nodal officer.",
        ],
        "required_docs": _STD_DOCS,
    },
    {
        "slug": "bc-mbc-free-education",
        "category": "TN BC/MBC/DNC",
        "title": "TN BC / MBC / DNC Free Education Scheme (UG)",
        "title_ta": "BC / MBC / DNC இலவச கல்வித் திட்டம் (இளங்கலை)",
        "amount": "Full tuition fee exemption (Govt / Aided Colleges)",
        "amount_ta": "முழு கல்விக் கட்டண விலக்கு (அரசு / உதவி பெறும் கல்லூரி)",
        "info_url": "https://bcmbcmw.tn.gov.in/welfschemes.htm",
        "portal_name": "TN BC/MBC Welfare Portal",
        "portal_name_ta": "தமிழ்நாடு பிற்படுத்தப்பட்டோர் நல போர்ட்டல்",
        "portal_url": "https://bcmbcmw.tn.gov.in/",
        "eligibility": [
            "BC / MBC / DNC students pursuing 3-year UG degree in Government or Govt-Aided colleges.",
            "First graduate in the family or annual family income within ₹2,50,000.",
        ],
        "eligibility_ta": [
            "அரசு அல்லது அரசு உதவி பெறும் கல்லூரிகளில் இளங்கலை பயிலும் BC / MBC / DNC மாணவர்கள்.",
            "குடும்ப ஆண்டு வருமானம் ₹2,50,000-க்குள் அல்லது முதல் பட்டதாரி.",
        ],
        "instructions": [
            "Keep your First Graduate Certificate ready if claiming exemption under that category.",
            "Cross-check name and community across Aadhaar and college admission records.",
        ],
        "required_docs": _STD_DOCS,
    },
    {
        "slug": "minority-postmatric",
        "category": "Minorities",
        "title": "Minority Community Post-Matric Scholarship (NSP)",
        "title_ta": "சிறுபான்மையினர் போஸ்ட் மெட்ரிக் உதவித்தொகை (NSP)",
        "amount": "Up to ₹10,000 + admission/tuition fees",
        "amount_ta": "₹10,000 வரை + கல்விக் கட்டணம்",
        "info_url": "https://scholarships.gov.in/",
        "portal_name": "National Scholarship Portal (NSP)",
        "portal_name_ta": "தேசிய உதவித்தொகை போர்ட்டல் (NSP)",
        "portal_url": "https://scholarships.gov.in/",
        "eligibility": [
            "Students belonging to notified minority communities (Muslim, Christian, Sikh, Buddhist, Jain, Parsi).",
            "Studying Class 11, 12, UG, PG, Diploma, or PhD.",
            "Annual family income within ₹2,00,000.",
        ],
        "eligibility_ta": [
            "இஸ்லாமியர், கிறிஸ்தவர், சீக்கியர், பௌத்தர், சமணர் ஆகிய சிறுபான்மையினர் மாணவர்கள்.",
            "குடும்ப ஆண்டு வருமானம் ₹2,00,000-க்குள் இருக்க வேண்டும்.",
        ],
        "instructions": [
            "Complete One-Time Registration (OTR) on NSP using Aadhaar e-KYC.",
            "Ensure bank account is Aadhaar-seeded for DBT credit.",
        ],
        "required_docs": _STD_DOCS,
    },
    {
        "slug": "nsp-csss",
        "category": "Central Govt",
        "title": "Central Sector Scheme of Scholarship (CSSS)",
        "title_ta": "மத்திய அரசின் கல்லூரி & பல்கலைக்கழக உதவித்தொகை (CSSS)",
        "amount": "₹12,000 – ₹20,000 / year",
        "amount_ta": "ஆண்டுக்கு ₹12,000 – ₹20,000",
        "info_url": "https://scholarships.gov.in/",
        "portal_name": "National Scholarship Portal (NSP)",
        "portal_name_ta": "தேசிய உதவித்தொகை போர்ட்டல் (NSP)",
        "portal_url": "https://scholarships.gov.in/",
        "eligibility": [
            "Open to ALL communities (SC, ST, SCC, BC, MBC, OC).",
            "Students pursuing regular UG or PG courses in recognized colleges/universities.",
            "Annual family income must not exceed ₹4,50,000.",
        ],
        "eligibility_ta": [
            "அனைத்து சமூக (SC, ST, BC, MBC, OC) மாணவர்களும் விண்ணப்பிக்கலாம்.",
            "குடும்ப ஆண்டு வருமானம் ₹4,50,000-க்குள் இருக்க வேண்டும்.",
        ],
        "instructions": [
            "Requires scoring above the 80th percentile in Class 12 board exams.",
            "Apply online on the National Scholarship Portal (NSP) before deadline.",
        ],
        "required_docs": _STD_DOCS,
    },
    {
        "slug": "nsp-pragati",
        "category": "Central Govt",
        "title": "AICTE Pragati Scholarship (Girl Students)",
        "title_ta": "AICTE பிரகதி உதவித்தொகை (மாணவியர் மட்டும்)",
        "amount": "₹50,000 / year",
        "amount_ta": "ஆண்டுக்கு ₹50,000",
        "info_url": "https://www.aicte-india.org/schemes/students-development-schemes/Pragati",
        "portal_name": "National Scholarship Portal (AICTE)",
        "portal_name_ta": "NSP / AICTE போர்ட்டல்",
        "portal_url": "https://scholarships.gov.in/",
        "eligibility": [
            "Exclusively for female students (all communities eligible).",
            "Enrolled in technical Degree (UG) or Diploma in AICTE-approved colleges.",
            "Annual family income must not exceed ₹8,00,000.",
        ],
        "eligibility_ta": [
            "அனைத்து சமூக மாணவியருக்கும் (பெண்கள் மட்டும்).",
            "AICTE அங்கீகாரம் பெற்ற கல்லூரிகளில் தொழில்நுட்ப UG / டிப்ளமோ பயில்பவர்கள்.",
            "குடும்ப ஆண்டு வருமானம் ₹8,00,000-க்குள் இருக்க வேண்டும்.",
        ],
        "instructions": [
            "Keep college admission letter, fee receipt, and income certificate ready.",
            "Maximum two girl children per family can avail this scheme.",
        ],
        "required_docs": _STD_DOCS,
    },
    {
        "slug": "nsp-nmms",
        "category": "Central Govt",
        "title": "National Means-cum-Merit Scholarship (NMMS)",
        "title_ta": "தேசிய வருவாய் வழி மற்றும் திறன் படிப்பு உதவித்தொகை (NMMS)",
        "amount": "₹12,000 / year",
        "amount_ta": "ஆண்டுக்கு ₹12,000",
        "info_url": "https://scholarships.gov.in/",
        "portal_name": "National Scholarship Portal (NSP)",
        "portal_name_ta": "தேசிய உதவித்தொகை போர்ட்டல் (NSP)",
        "portal_url": "https://scholarships.gov.in/",
        "eligibility": [
            "Open to ALL communities studying in Government or Govt-Aided schools only.",
            "Classes 9 to 12 (selected via Class 8 NMMS exam).",
            "Annual family income must not exceed ₹3,50,000.",
        ],
        "eligibility_ta": [
            "அரசு அல்லது அரசு உதவி பெறும் பள்ளிகளில் 9–12 வகுப்பு பயிலும் அனைத்து சமூக மாணவர்களும்.",
            "குடும்ப ஆண்டு வருமானம் ₹3,50,000-க்குள் இருக்க வேண்டும்.",
        ],
        "instructions": [
            "Private school students are not eligible for NMMS.",
            "Ensure bank account is linked with Aadhaar for NSP DBT payments.",
        ],
        "required_docs": _STD_DOCS,
    },
    {
        "slug": "sbi-asha",
        "category": "Private / Bank CSR",
        "title": "SBI Asha Scholarship Program (State Bank of India)",
        "title_ta": "SBI ஆஷா உதவித்தொகைத் திட்டம் (வங்கி)",
        "amount": "₹15,000 – ₹70,000 / year",
        "amount_ta": "ஆண்டுக்கு ₹15,000 – ₹70,000",
        "info_url": "https://www.buddy4study.com/page/sbi-asha-scholarship-program",
        "portal_name": "SBI Asha (Buddy4Study)",
        "portal_name_ta": "SBI ஆஷா போர்ட்டல்",
        "portal_url": "https://www.buddy4study.com/page/sbi-asha-scholarship-program",
        "eligibility": [
            "Open to ALL communities and ALL religions across India.",
            "Students in Classes 6–12, UG, PG, or Diploma/IIT/IIM courses.",
            "Annual family income within ₹3,00,000 (school) / ₹6,00,000 (college).",
        ],
        "eligibility_ta": [
            "அனைத்து சமூக மற்றும் மத மாணவர்களும் விண்ணப்பிக்கலாம்.",
            "பள்ளி (6–12), UG, PG, டிப்ளமோ மாணவர்கள்; குடும்ப வருமானம் ₹3L–₹6L-க்குள்.",
        ],
        "instructions": [
            "Minimum 75% marks in the previous academic year required.",
            "Scan fee receipt, admission proof, marksheet, and income certificate before applying.",
        ],
        "required_docs": _STD_DOCS,
    },
    {
        "slug": "hdfc-parivartan",
        "category": "Private / Bank CSR",
        "title": "HDFC Bank Parivartan's ECSS Programme",
        "title_ta": "HDFC வங்கி பரிவர்த்தன் உதவித்தொகைத் திட்டம்",
        "amount": "₹15,000 – ₹75,000 / year",
        "amount_ta": "ஆண்டுக்கு ₹15,000 – ₹75,000",
        "info_url": "https://www.buddy4study.com/page/hdfc-bank-parivartans-ecss-programme",
        "portal_name": "HDFC Parivartan Portal",
        "portal_name_ta": "HDFC பரிவர்த்தன் போர்ட்டல்",
        "portal_url": "https://www.buddy4study.com/page/hdfc-bank-parivartans-ecss-programme",
        "eligibility": [
            "Open to ALL communities and ALL religions (Govt & Private schools/colleges).",
            "Classes 1–12, Diploma, UG, and PG students.",
            "Annual family income must not exceed ₹2,50,000.",
        ],
        "eligibility_ta": [
            "அனைத்து சமூக மற்றும் மத மாணவர்களும் (அரசு / தனியார்).",
            "குடும்ப ஆண்டு வருமானம் ₹2,50,000-க்குள் இருக்க வேண்டும்.",
        ],
        "instructions": [
            "Keep personal/family crisis proof ready if applying under the need-based category.",
            "Minimum 55% marks in the previous qualifying exam.",
        ],
        "required_docs": _STD_DOCS,
    },
    {
        "slug": "reliance-foundation",
        "category": "Private / Bank CSR",
        "title": "Reliance Foundation Undergraduate Scholarship",
        "title_ta": "ரிலையன்ஸ் அறக்கட்டளை இளங்கலை உதவித்தொகை",
        "amount": "Up to ₹2,00,000 (degree duration)",
        "amount_ta": "₹2,00,000 வரை (பட்டப்படிப்பு காலம் முழுவதும்)",
        "info_url": "https://www.scholarships.reliancefoundation.org/",
        "portal_name": "Reliance Foundation Portal",
        "portal_name_ta": "ரிலையன்ஸ் அறக்கட்டளை போர்ட்டல்",
        "portal_url": "https://www.scholarships.reliancefoundation.org/",
        "eligibility": [
            "Open to ALL communities and ALL religions.",
            "1st-year regular Undergraduate (UG) students in any stream (Govt or Private college).",
            "Annual household income up to ₹15,00,000 (preference for under ₹2.5L).",
        ],
        "eligibility_ta": [
            "அனைத்து சமூக மற்றும் மத மாணவர்களும் (அரசு / தனியார் கல்லூரி).",
            "இளங்கலை (UG) மாணவர்கள்; குடும்ப வருமானம் ₹15,00,000-க்குள்.",
        ],
        "instructions": [
            "Includes an online aptitude test as part of selection.",
            "Upload Class 10 & 12 marksheets, bonafide certificate, and income proof.",
        ],
        "required_docs": _STD_DOCS,
    },
    {
        "slug": "tata-capital-pankh",
        "category": "Private / Bank CSR",
        "title": "Tata Capital Pankh Scholarship Program",
        "title_ta": "டாடா கேபிடல் பங்க் உதவித்தொகைத் திட்டம்",
        "amount": "Up to 80% of tuition fees (max ₹12,000 – ₹50,000)",
        "amount_ta": "கல்விக் கட்டணத்தில் 80% வரை (₹12,000 – ₹50,000)",
        "info_url": "https://www.buddy4study.com/page/tata-capital-pankh-scholarship-program",
        "portal_name": "Tata Capital Pankh Portal",
        "portal_name_ta": "டாடா கேபிடல் போர்ட்டல்",
        "portal_url": "https://www.buddy4study.com/page/tata-capital-pankh-scholarship-program",
        "eligibility": [
            "Open to ALL communities and ALL religions.",
            "Students in Classes 11–12, Diploma, or Undergraduate (UG) courses.",
            "Annual family income must not exceed ₹2,50,000.",
        ],
        "eligibility_ta": [
            "அனைத்து சமூக மற்றும் மத மாணவர்களும்.",
            "11–12, டிப்ளமோ அல்லது UG மாணவர்கள்; குடும்ப வருமானம் ₹2,50,000-க்குள்.",
        ],
        "instructions": [
            "Requires minimum 60% marks in the previous academic year.",
            "Verify name and bank details before final upload.",
        ],
        "required_docs": _STD_DOCS,
    },
])

for _s in SCHOLARSHIPS:
    _s.setdefault("category", "TN State (ADW)")
    _st, _en = _SCHEDULE.get(_s["slug"], ("01 Jul", "31 Oct"))
    _s.setdefault("start_date", f"{_st} 2026")
    _s.setdefault("end_date", f"{_en} 2026")

SCHOLARSHIPS_BY_SLUG = {s["slug"]: s for s in SCHOLARSHIPS}


def correction_guide_for(document_type: str | None) -> dict:
    """Return where & how to fix a document mistake with official portal URL."""
    dt = (document_type or "").lower()
    if "aadhaar" in dt:
        return {
            "where": "UIDAI myAadhaar Portal / Nearest Aadhaar Seva Kendra",
            "where_ta": "UIDAI myAadhaar இணையதளம் / அருகிலுள்ள ஆதார் சேவா மையம்",
            "how": "Log in with Aadhaar OTP to update name, DOB, or address using valid supporting proof (PAN/Passport/Marksheet). Download updated e-Aadhaar after approval.",
            "how_ta": "ஆதார் OTP மூலம் உள்நுழைந்து பெயர், பிறந்த தேதி அல்லது முகவரியை சரியான ஆவணத்துடன் திருத்த விண்ணப்பிக்கவும்.",
            "url": "https://myaadhaar.uidai.gov.in/",
            "link_label": "UIDAI myAadhaar Portal",
        }
    if any(k in dt for k in ("community", "income", "nativity", "first_graduate", "certificate")):
        return {
            "where": "Tamil Nadu e-Sevai Portal / Nearest e-Sevai Centre (Taluk Office)",
            "where_ta": "தமிழ்நாடு இ-சேவை இணையதளம் / அருகிலுள்ள இ-சேவை மையம் (வட்டாட்சியர் அலுவலகம்)",
            "how": "Apply for re-issue or fresh certificate with corrected Aadhaar, ration card, and school TC via e-Sevai. Renew expired Income Certificates before scholarship submission.",
            "how_ta": "சரியான ஆதார், குடும்ப அட்டை மற்றும் பள்ளிச் சான்றிதழுடன் இ-சேவை மையத்தில் புதிய / திருத்தப்பட்ட சான்றிதழுக்கு விண்ணப்பிக்கவும்.",
            "url": "https://www.tnesevai.tn.gov.in/",
            "link_label": "TN e-Sevai Official Portal",
        }
    if "bank" in dt or "passbook" in dt:
        return {
            "where": "Your Bank Home Branch / Net Banking / NPCI Seeding",
            "where_ta": "உங்கள் வங்கி கிளை / நெட் பேங்கிங் / NPCI ஆதார் இணைப்பு",
            "how": "Submit an Aadhaar copy and KYC form at your bank branch to correct account holder name and ensure Aadhaar–NPCI DBT seeding is active.",
            "how_ta": "வங்கி கிளையில் ஆதார் நகல் மற்றும் KYC படிவம் கொடுத்து பெயர் மற்றும் ஆதார்–வங்கி இணைப்பைச் (DBT) சரிசெய்யவும்.",
            "url": "https://www.npci.org.in/",
            "link_label": "NPCI Official Website",
        }
    if "photo" in dt:
        return {
            "where": "Re-scan / Upload Clear Passport Photo",
            "where_ta": "தெளிவான பாஸ்போர்ட் அளவு புகைப்படத்தைப் பதிவேற்றவும்",
            "how": "Upload a recent front-facing passport photo (plain background, JPG/PNG, 20 KB–100 KB) before applying on the scholarship portal.",
            "how_ta": "தெளிவான பின்னணி கொண்ட சமீபத்திய பாஸ்போர்ட் அளவு புகைப்படத்தை (JPG/PNG, 20–100 KB) பதிவேற்றவும்.",
            "url": "https://umisdashboard.tnega.org/",
            "link_label": "UMIS Scholarship Portal",
        }
    return {
        "where": "TN ADW Scholarships / UMIS Portal / College Nodal Officer",
        "where_ta": "தமிழ்நாடு ஆதி திராவிடர் நல உதவித்தொகை / UMIS போர்ட்டல் / கல்லூரி அலுவலர்",
        "how": "Verify spelling, certificate validity, and original document scan quality. Contact your institution nodal officer or helpline 1800 599 7638 for correction guidance.",
        "how_ta": "எழுத்துப்பிழை, சான்றிதழ் செல்லுபடியாகும் தேதி மற்றும் ஸ்கேன் தெளிவைச் சரிபார்த்து, உதவி எண் 1800 599 7638-ஐத் தொடர்பு கொள்ளவும்.",
        "url": "https://tnadw.tn.gov.in/scholarships",
        "link_label": "TN ADW Scholarships Portal",
    }


def evaluate_eligibility(institution: str, level: str, religion: str, community: str, income: int | None, gender: str) -> list[dict]:
    """Evaluate all 9 ADW scholarships and return availability + clear reasons."""
    inst = (institution or "").strip().lower()
    lvl = (level or "").strip().lower()
    comm = (community or "").strip().upper()
    rel = (religion or "").strip().lower()
    gen = (gender or "").strip().lower()

    is_adw_comm = comm in ("SC", "ST", "SCC")
    is_school = inst in ("govt_school", "aided_school", "pvt_school")
    is_govt_or_aided_school = inst in ("govt_school", "aided_school")
    is_college = inst in ("govt_college", "pvt_college")

    results = []
    for sch in SCHOLARSHIPS:
        slug = sch["slug"]
        cat = sch.get("category", "TN State (ADW)")
        reasons = []
        reasons_ta = []

        # --- TN State (ADW) SC / ST / SCC schemes ---
        if cat == "TN State (ADW)":
            if not is_adw_comm:
                reasons.append(f"Community '{comm}' is not eligible under ADW schemes (only SC / ST / SCC communities qualify).")
                reasons_ta.append(f"'{comm}' சமூகம் ஆதி திராவிடர் நலத் திட்டத்திற்குத் தகுதியற்றது (SC / ST / SCC மட்டுமே).")
            elif comm == "SCC" and slug in ("prematric", "girl-child-incentive"):
                reasons.append("SCC (Christian converts) are primarily covered under state post-matric / special schemes rather than this school scheme.")
                reasons_ta.append("மதம் மாறிய கிறிஸ்தவர்கள் (SCC) பெரும்பாலும் போஸ்ட் மெட்ரிக் / சிறப்புத் திட்டங்களின் கீழ் உள்ளடக்கப்படுகின்றனர்.")

            if comm == "SC" and rel not in ("hindu", "sikh", "buddhist"):
                reasons.append(f"For religion '{religion.title()}', SC status may be classified as SCC (if Christian) or require Minority Scholarship verification.")
                reasons_ta.append("இந்த மதத்திற்கு SC சான்றிதழ் பொருந்தாமல் SCC அல்லது சிறுபான்மையினர் உதவித்தொகையாக இருக்கலாம்.")

        # --- TN BC / MBC / DNC schemes ---
        elif slug == "bc-mbc-postmatric":
            if comm not in ("BC", "MBC"):
                reasons.append(f"Only BC / MBC / DNC communities qualify (selected: '{comm}').")
                reasons_ta.append(f"BC / MBC / DNC சமூகத்தினர் மட்டுமே தகுதியுடையவர்கள் ('{comm}' அல்ல).")
            if lvl not in ("class_11_12", "ug", "pg", "diploma", "law_final"):
                reasons.append("Requires Class 11–12, UG, PG, Diploma, or professional course enrollment.")
                reasons_ta.append("11–12, UG, PG, டிப்ளமோ அல்லது தொழிற்படிப்பு மாணவர்கள் மட்டுமே தகுதியுடையவர்கள்.")
            if income is not None and income > 250000:
                reasons.append(f"Annual family income ₹{income:,} exceeds the ₹2,50,000 limit.")
                reasons_ta.append(f"குடும்ப வருமானம் ₹{income:,} என்பது ₹2,50,000 வரம்பை விட அதிகம்.")

        elif slug == "bc-mbc-free-education":
            if comm not in ("BC", "MBC"):
                reasons.append(f"Only BC / MBC / DNC communities qualify (selected: '{comm}').")
                reasons_ta.append(f"BC / MBC / DNC சமூகத்தினர் மட்டுமே தகுதியுடையவர்கள் ('{comm}' அல்ல).")
            if inst != "govt_college" or lvl != "ug":
                reasons.append("Requires UG degree enrollment in a Government / Govt-Aided college.")
                reasons_ta.append("அரசு அல்லது அரசு உதவி பெறும் கல்லூரியில் இளங்கலை (UG) படிப்பு தேவை.")
            if income is not None and income > 250000:
                reasons.append(f"Annual family income ₹{income:,} exceeds the ₹2,50,000 limit (unless First Graduate).")
                reasons_ta.append(f"குடும்ப வருமானம் ₹{income:,} என்பது ₹2,50,000 வரம்பை விட அதிகம்.")

        # --- Minority Community scheme ---
        elif slug == "minority-postmatric":
            if rel not in ("muslim", "christian", "sikh", "buddhist", "jain"):
                reasons.append(f"Only notified minority religions qualify (Muslim, Christian, Sikh, Buddhist, Jain; selected: '{religion.title()}').")
                reasons_ta.append("இஸ்லாமியர், கிறிஸ்தவர், சீக்கியர், பௌத்தர், சமணர் ஆகிய சிறுபான்மையினர் மட்டுமே தகுதியுடையவர்கள்.")
            if lvl not in ("class_11_12", "ug", "pg", "diploma", "phd", "law_final"):
                reasons.append("Requires Class 11–12 or college/university enrollment.")
                reasons_ta.append("11–12 அல்லது கல்லூரி / பல்கலைக்கழகப் படிப்பு தேவை.")
            if income is not None and income > 200000:
                reasons.append(f"Annual family income ₹{income:,} exceeds the ₹2,00,000 limit.")
                reasons_ta.append(f"குடும்ப வருமானம் ₹{income:,} என்பது ₹2,00,000 வரம்பை விட அதிகம்.")

        # --- Central Government schemes (Open to all communities) ---
        elif slug == "nsp-csss":
            if not is_college or lvl not in ("ug", "pg"):
                reasons.append("Requires regular UG or PG enrollment in a college/university.")
                reasons_ta.append("கல்லூரி / பல்கலைக்கழகத்தில் வழக்கமான UG அல்லது PG படிப்பு தேவை.")
            if income is not None and income > 450000:
                reasons.append(f"Annual family income ₹{income:,} exceeds the ₹4,50,000 limit.")
                reasons_ta.append(f"குடும்ப வருமானம் ₹{income:,} என்பது ₹4,50,000 வரம்பை விட அதிகம்.")

        elif slug == "nsp-pragati":
            if gen != "female":
                reasons.append("AICTE Pragati is exclusively for female students.")
                reasons_ta.append("AICTE பிரகதி உதவித்தொகை மாணவியருக்கு (பெண்கள்) மட்டுமே.")
            if not is_college or lvl not in ("ug", "diploma"):
                reasons.append("Requires technical UG Degree or Diploma enrollment.")
                reasons_ta.append("தொழில்நுட்ப UG அல்லது டிப்ளமோ படிப்பு தேவை.")
            if income is not None and income > 800000:
                reasons.append(f"Annual family income ₹{income:,} exceeds the ₹8,00,000 limit.")
                reasons_ta.append(f"குடும்ப வருமானம் ₹{income:,} என்பது ₹8,00,000 வரம்பை விட அதிகம்.")

        elif slug == "nsp-nmms":
            if not is_govt_or_aided_school or lvl not in ("class_9_10", "class_11_12"):
                reasons.append("Only Class 9–12 students in Government or Govt-Aided schools qualify (private schools excluded).")
                reasons_ta.append("அரசு அல்லது அரசு உதவி பெறும் பள்ளிகளில் 9–12 வகுப்பு பயில்பவர்கள் மட்டுமே தகுதியுடையவர்கள்.")
            if income is not None and income > 350000:
                reasons.append(f"Annual family income ₹{income:,} exceeds the ₹3,50,000 limit.")
                reasons_ta.append(f"குடும்ப வருமானம் ₹{income:,} என்பது ₹3,50,000 வரம்பை விட அதிகம்.")

        # --- Private / Bank / Company CSR schemes (Open to all communities & religions) ---
        elif slug == "sbi-asha":
            if lvl not in ("class_3_8", "class_9_10", "class_11_12", "ug", "pg", "diploma"):
                reasons.append("Requires school (Class 6–12), UG, PG, or Diploma enrollment.")
                reasons_ta.append("பள்ளி (6–12), UG, PG அல்லது டிப்ளமோ படிப்பு தேவை.")
            cap = 300000 if is_school else 600000
            if income is not None and income > cap:
                reasons.append(f"Annual family income ₹{income:,} exceeds the ₹{cap:,} limit.")
                reasons_ta.append(f"குடும்ப வருமானம் ₹{income:,} என்பது ₹{cap:,} வரம்பை விட அதிகம்.")

        elif slug == "hdfc-parivartan":
            if lvl not in ("class_3_8", "class_9_10", "class_11_12", "ug", "pg", "diploma"):
                reasons.append("Requires school (Class 1–12), Diploma, UG, or PG enrollment.")
                reasons_ta.append("பள்ளி, டிப்ளமோ, UG அல்லது PG படிப்பு தேவை.")
            if income is not None and income > 250000:
                reasons.append(f"Annual family income ₹{income:,} exceeds the ₹2,50,000 limit.")
                reasons_ta.append(f"குடும்ப வருமானம் ₹{income:,} என்பது ₹2,50,000 வரம்பை விட அதிகம்.")

        elif slug == "reliance-foundation":
            if not is_college or lvl != "ug":
                reasons.append("Only regular Undergraduate (UG) college/university students qualify.")
                reasons_ta.append("இளங்கலை (UG) கல்லூரி / பல்கலைக்கழக மாணவர்கள் மட்டுமே தகுதியுடையவர்கள்.")
            if income is not None and income > 1500000:
                reasons.append(f"Annual family income ₹{income:,} exceeds the ₹15,00,000 limit.")
                reasons_ta.append(f"குடும்ப வருமானம் ₹{income:,} என்பது ₹15,00,000 வரம்பை விட அதிகம்.")

        elif slug == "tata-capital-pankh":
            if lvl not in ("class_11_12", "diploma", "ug"):
                reasons.append("Requires Class 11–12, Diploma, or Undergraduate (UG) enrollment.")
                reasons_ta.append("11–12, டிப்ளமோ அல்லது UG படிப்பு தேவை.")
            if income is not None and income > 250000:
                reasons.append(f"Annual family income ₹{income:,} exceeds the ₹2,50,000 limit.")
                reasons_ta.append(f"குடும்ப வருமானம் ₹{income:,} என்பது ₹2,50,000 வரம்பை விட அதிகம்.")

        # 3. Scheme-specific level, institution, income & gender rules
        if slug == "prematric":
            if not is_school or lvl not in ("class_9_10",):
                reasons.append("Only Class 9 & 10 school students are eligible.")
                reasons_ta.append("9 மற்றும் 10-ஆம் வகுப்பு பள்ளி மாணவர்கள் மட்டுமே தகுதியுடையவர்கள்.")
            if income is not None and income > 250000:
                reasons.append(f"Annual family income ₹{income:,} exceeds the ₹2,50,000 limit.")
                reasons_ta.append(f"குடும்ப வருமானம் ₹{income:,} என்பது ₹2,50,000 வரம்பை விட அதிகம்.")

        elif slug == "postmatric":
            if lvl not in ("class_11_12", "ug", "pg", "diploma", "law_final"):
                reasons.append("Requires Class 11–12, UG, PG, Diploma, or professional course enrollment.")
                reasons_ta.append("11–12 வகுப்பு, UG, PG, டிப்ளமோ அல்லது தொழிற்படிப்பு மாணவர்கள் மட்டுமே தகுதியுடையவர்கள்.")
            if income is not None and income > 250000:
                reasons.append(f"Annual family income ₹{income:,} exceeds the ₹2,50,000 limit.")
                reasons_ta.append(f"குடும்ப வருமானம் ₹{income:,} என்பது ₹2,50,000 வரம்பை விட அதிகம்.")

        elif slug == "higher-education-special":
            if not is_college or lvl not in ("ug", "pg", "diploma"):
                reasons.append("Only college/university students (UG / PG / Diploma) staying in recognized hostels qualify.")
                reasons_ta.append("கல்லூரி விடுதிகளில் தங்கிப் பயிலும் UG / PG / டிப்ளமோ மாணவர்கள் மட்டுமே தகுதியுடையவர்கள்.")
            if income is not None and income > 250000:
                reasons.append(f"Annual family income ₹{income:,} exceeds the ₹2,50,000 limit.")
                reasons_ta.append(f"குடும்ப வருமானம் ₹{income:,} என்பது ₹2,50,000 வரம்பை விட அதிகம்.")

        elif slug == "overseas":
            if lvl not in ("overseas", "pg", "phd"):
                reasons.append("Only Master's / PhD applicants admitted to top foreign universities qualify.")
                reasons_ta.append("வெளிநாட்டு பல்கலைக்கழகங்களில் முதுகலை / PhD சேர்க்கை பெற்றவர்கள் மட்டுமே தகுதியுடையவர்கள்.")
            if income is not None and income > 800000:
                reasons.append(f"Annual family income ₹{income:,} exceeds the ₹8,00,000 limit.")
                reasons_ta.append(f"குடும்ப வருமானம் ₹{income:,} என்பது ₹8,00,000 வரம்பை விட அதிகம்.")

        elif slug == "phd":
            if lvl != "phd" or not is_college:
                reasons.append("Only full-time PhD scholars in recognized universities/colleges qualify.")
                reasons_ta.append("அங்கீகரிக்கப்பட்ட பல்கலைக்கழகங்களில் முழுநேர PhD மாணவர்கள் மட்டுமே தகுதியுடையவர்கள்.")
            if income is not None and income > 800000:
                reasons.append(f"Annual family income ₹{income:,} exceeds the ₹8,00,000 limit.")
                reasons_ta.append(f"குடும்ப வருமானம் ₹{income:,} என்பது ₹8,00,000 வரம்பை விட அதிகம்.")

        elif slug == "state-special-postmatric":
            if lvl not in ("class_11_12", "ug", "pg", "diploma", "law_final"):
                reasons.append("Applicable to post-matriculation courses (Class 11 to PG / Diploma).")
                reasons_ta.append("11-ஆம் வகுப்பு முதல் PG / டிப்ளமோ வரையிலான படிப்புகளுக்கு மட்டுமே பொருந்தும்.")

        elif slug == "law-internship":
            if lvl != "law_final" or not is_college:
                reasons.append("Only final-year Law College students qualify.")
                reasons_ta.append("சட்டக் கல்லூரி இறுதி ஆண்டு மாணவர்கள் மட்டுமே தகுதியுடையவர்கள்.")

        elif slug == "girl-child-incentive":
            if gen != "female":
                reasons.append("This scheme is exclusively for girl students.")
                reasons_ta.append("இந்தத் திட்டம் மாணவியருக்கு (பெண்கள்) மட்டுமே.")
            if not is_govt_or_aided_school or lvl not in ("class_3_8", "class_9_10"):
                reasons.append("Requires enrollment in a Government or Govt-aided school.")
                reasons_ta.append("அரசு அல்லது அரசு உதவி பெறும் பள்ளியில் பயிலும் மாணவியர் மட்டுமே தகுதியுடையவர்கள்.")

        elif slug == "skill-voucher":
            if lvl not in ("skill", "diploma", "ug", "class_11_12"):
                reasons.append("Requires enrollment in an approved skill certification / vocational program.")
                reasons_ta.append("அங்கீகரிக்கப்பட்ட திறன் மேம்பாட்டுப் பயிற்சியில் சேர்ந்திருக்க வேண்டும்.")

        eligible = len(reasons) == 0
        results.append({
            "scholarship": sch,
            "eligible": eligible,
            "reasons": reasons if reasons else ["Matches community, institution, course level, and income guidelines."],
            "reasons_ta": reasons_ta if reasons_ta else ["சமூகம், கல்வி நிறுவனம், படிப்பு மற்றும் வருமான வரம்பிற்குப் பொருந்துகிறது."],
        })

    # Sort available scholarships first
    results.sort(key=lambda r: (not r["eligible"], r["scholarship"]["title"]))
    return results

