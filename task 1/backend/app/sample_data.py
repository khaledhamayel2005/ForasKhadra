from app.models import Opportunity


SAMPLE_OPPORTUNITIES: list[Opportunity] = [
    Opportunity(
        id="green-futures-scholarship",
        title="Green Futures Undergraduate Scholarship 2026",
        provider="European Climate Education Fund",
        opportunity_type="Scholarship",
        country_or_region="Europe / international applicants",
        deadline="2026-08-15",
        summary=(
            "Fully funded undergraduate scholarship for students interested in climate, "
            "renewable energy, and environmental policy."
        ),
        description=(
            "The European Climate Education Fund invites international applicants aged 18-25 "
            "to apply for the Green Futures Undergraduate Scholarship 2026. The scholarship "
            "covers tuition, monthly living stipend, health insurance, visa support, and one "
            "round-trip flight. Eligible applicants should hold a high school diploma or be in "
            "their first year of undergraduate study, demonstrate interest in renewable energy, "
            "climate adaptation, agriculture technology, or environmental policy, and have at "
            "least intermediate English. Required documents include CV or resume, transcript, "
            "passport, motivation letter, two recommendation letters, and proof of English level. "
            "Applicants from MENA countries are strongly encouraged to apply. Deadline: 2026-08-15. "
            "Applications must be submitted through the official fund portal."
        ),
        tags=["scholarship", "climate", "renewable energy", "fully funded"],
        risk_hint="Low",
    ),
    Opportunity(
        id="data-impact-internship",
        title="Data for Social Impact Remote Internship",
        provider="MENA Civic Tech Lab",
        opportunity_type="Internship",
        country_or_region="Remote / MENA",
        deadline="2026-07-10",
        summary=(
            "Part-time remote internship for students or graduates with Python, spreadsheets, "
            "research, and communication skills."
        ),
        description=(
            "MENA Civic Tech Lab is offering a 10-week remote internship for young people aged "
            "20-30 based in the MENA region. Interns will clean public datasets, prepare short "
            "research briefs, and support dashboards for education and employment programs. "
            "Required skills include Python basics, Excel or Google Sheets, data cleaning, "
            "online research, and professional communication in English. Arabic is a plus. "
            "The internship is paid with a modest monthly stipend and requires 12-15 hours per week. "
            "Required documents: CV, short portfolio or GitHub link, and a one-page statement of interest. "
            "Deadline: 2026-07-10. Interviews will be conducted online."
        ),
        tags=["internship", "remote", "data", "paid"],
        risk_hint="Low",
    ),
    Opportunity(
        id="agritech-training",
        title="AgriTech Youth Training and Demo Day",
        provider="Regional Innovation Hub",
        opportunity_type="Training program",
        country_or_region="Jordan, Palestine, Lebanon",
        deadline="2026-09-30",
        summary=(
            "Hybrid training for youth building practical agriculture technology projects, "
            "with partial travel support."
        ),
        description=(
            "Regional Innovation Hub invites youth aged 18-35 from Jordan, Palestine, and Lebanon "
            "to join a 6-week hybrid training program in smart agriculture and water-saving solutions. "
            "Participants will attend online workshops and a final in-person demo day in Amman. "
            "The program is best suited for applicants with interest in agriculture, engineering, "
            "environmental science, business, product design, or community projects. Basic English "
            "is acceptable, but participants should be comfortable working in teams. Partial travel "
            "support is available for selected participants, but accommodation is not guaranteed. "
            "Required documents: application form, CV, and a short project idea. Deadline: 2026-09-30."
        ),
        tags=["training", "agritech", "hybrid", "partial funding"],
        risk_hint="Medium",
    ),
    Opportunity(
        id="global-ambassador-alert",
        title="Global Youth Ambassador Certificate Program",
        provider="Global Winners Academy",
        opportunity_type="Certificate program",
        country_or_region="Online",
        deadline=None,
        summary=(
            "Unclear online program promising guaranteed awards and visa sponsorship after a paid application."
        ),
        description=(
            "Global Winners Academy announces an exclusive Global Youth Ambassador Certificate "
            "Program for all students worldwide. Participants are promised a guaranteed certificate, "
            "guaranteed scholarship recommendation, and priority visa sponsorship for future conferences. "
            "Applicants must pay a 75 USD processing fee before receiving full program details. "
            "The organization does not list a physical address, official registration number, named partners, "
            "or a clear deadline. Applications are accepted by sending passport copy, CV, and payment receipt "
            "to globalwinnersacademy.apply@gmail.com or by WhatsApp. Limited seats, immediate payment required."
        ),
        tags=["certificate", "online", "verify carefully", "red flags"],
        risk_hint="High",
    ),
]


def list_opportunities() -> list[Opportunity]:
    return SAMPLE_OPPORTUNITIES


def get_opportunity(opportunity_id: str) -> Opportunity | None:
    return next((item for item in SAMPLE_OPPORTUNITIES if item.id == opportunity_id), None)

