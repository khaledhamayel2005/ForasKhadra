from __future__ import annotations

import re
from datetime import date, datetime

from app.models import AnalysisReport, Opportunity, ScoreSignal, UserProfile


RESPONSIBLE_NOTE = (
    "This report is decision support, not legal, immigration, financial, or safety advice. "
    "Always verify details, eligibility, deadlines, and fees from official sources before applying."
)


def build_fallback_report(
    opportunity_text: str,
    profile: UserProfile,
    opportunity: Opportunity | None = None,
    reason: str = "No AI API key was configured, so a deterministic demo analysis was used.",
) -> AnalysisReport:
    text = _clean_text(opportunity_text)
    lowered = text.lower()
    score = 58
    fit_reasons: list[str] = []
    concerns: list[str] = []
    missing: list[str] = []
    signals: list[ScoreSignal] = []

    score += _apply_country_signal(lowered, profile, fit_reasons, concerns, signals)
    score += _apply_age_signal(lowered, profile, fit_reasons, concerns, missing, signals)
    score += _apply_education_signal(lowered, profile, fit_reasons, concerns, missing, signals)
    score += _apply_field_signal(lowered, profile, fit_reasons, concerns, signals)
    score += _apply_skill_signal(lowered, profile, fit_reasons, concerns, missing, signals)
    score += _apply_language_signal(lowered, profile, fit_reasons, concerns, missing, signals)
    score += _apply_document_signal(lowered, profile, fit_reasons, missing, signals)
    score += _apply_travel_signal(lowered, profile, fit_reasons, concerns, missing, signals)
    score += _apply_funding_signal(lowered, profile, fit_reasons, concerns, signals)

    red_flags = _detect_red_flags(lowered, opportunity)
    risk_level = _risk_level(red_flags, opportunity)
    if risk_level == "High":
        score -= 28
    elif risk_level == "Medium":
        score -= 10

    deadline_date = _extract_deadline(opportunity, text)
    urgency, deadline_analysis, deadline_penalty = _deadline_analysis(deadline_date, lowered)
    score += deadline_penalty

    score = max(0, min(100, score))
    decision = _decision_from(score, risk_level, deadline_analysis)
    confidence = _confidence(text, profile, opportunity, red_flags)

    if not fit_reasons:
        fit_reasons.append("The profile has some general overlap, but the opportunity text needs closer verification.")
    if not concerns:
        concerns.append("No major profile mismatch was detected from the available text.")
    if not missing:
        missing.append("No specific missing requirement was detected; still verify the official eligibility page.")
    if not red_flags:
        red_flags.append("No obvious red flags were detected, but official source verification is still required.")

    checklist = _application_checklist(lowered, missing)
    action_plan = _action_plan(decision, risk_level, urgency)
    next_steps = _next_steps(decision, risk_level)

    return AnalysisReport(
        decision=decision,
        fit_score=score,
        confidence=confidence,
        urgency=urgency,
        risk_level=risk_level,
        opportunity_summary=_summary(opportunity, text),
        eligibility_analysis=_eligibility_summary(score, fit_reasons, concerns, missing),
        fit_reasons=fit_reasons[:8],
        concerns=concerns[:8],
        missing_requirements=missing[:10],
        application_checklist=checklist[:12],
        deadline_analysis=deadline_analysis,
        potential_red_flags=red_flags[:10],
        action_plan=action_plan,
        suggested_next_steps=next_steps,
        score_breakdown=_ensure_signals(signals, risk_level, urgency),
        responsible_ai_note=RESPONSIBLE_NOTE,
        analysis_notes=reason,
        analysis_mode="demo-fallback",
    )


def _clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def _summary(opportunity: Opportunity | None, text: str) -> str:
    if opportunity:
        return f"{opportunity.title} by {opportunity.provider}: {opportunity.summary}"
    if len(text) <= 360:
        return text
    return f"{text[:357].rstrip()}..."


def _eligibility_summary(score: int, fit_reasons: list[str], concerns: list[str], missing: list[str]) -> str:
    fit = " ".join(fit_reasons[:2])
    issue = " ".join((concerns + missing)[:2])
    return (
        f"The current profile receives a fit score of {score}/100 based on visible eligibility clues. "
        f"{fit} {issue}"
    ).strip()


def _apply_country_signal(
    text: str,
    profile: UserProfile,
    fit_reasons: list[str],
    concerns: list[str],
    signals: list[ScoreSignal],
) -> int:
    country = profile.country_region.lower()
    broad_terms = ["international", "worldwide", "global", "all countries", "mena", "middle east", "remote"]
    if country and country in text:
        fit_reasons.append(f"The opportunity text mentions {profile.country_region}, which supports geographic fit.")
        signals.append(_signal("Location fit", "positive", "The profile region appears in the opportunity text."))
        return 10
    if any(term in text for term in broad_terms):
        fit_reasons.append("The opportunity appears open to international, regional, or remote applicants.")
        signals.append(_signal("Location fit", "positive", "The opportunity uses broad or remote eligibility language."))
        return 7
    concerns.append("The eligible countries or regions are not clearly aligned with the profile.")
    signals.append(_signal("Location fit", "neutral", "Location eligibility needs confirmation."))
    return -3


def _apply_age_signal(
    text: str,
    profile: UserProfile,
    fit_reasons: list[str],
    concerns: list[str],
    missing: list[str],
    signals: list[ScoreSignal],
) -> int:
    age_range = _find_age_range(text)
    if not age_range:
        signals.append(_signal("Age eligibility", "neutral", "No clear age range was found."))
        return 0

    lower, upper = age_range
    if lower <= profile.age <= upper:
        fit_reasons.append(f"Age {profile.age} fits the visible age range of {lower}-{upper}.")
        signals.append(_signal("Age eligibility", "positive", "The profile age fits the visible range."))
        return 8

    concerns.append(f"Age {profile.age} does not appear to fit the visible age range of {lower}-{upper}.")
    missing.append("Confirm whether the age requirement has exceptions or flexible eligibility.")
    signals.append(_signal("Age eligibility", "negative", "The profile age appears outside the visible range."))
    return -22


def _find_age_range(text: str) -> tuple[int, int] | None:
    patterns = [
        r"(?:aged|ages|age|between)\D{0,20}(\d{2})\D{1,12}(\d{2})",
        r"(\d{2})\s*[-–]\s*(\d{2})\s*(?:years|year|yrs|yo|old)?",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            a, b = sorted((int(match.group(1)), int(match.group(2))))
            if 13 <= a <= 80 and 13 <= b <= 80 and a != b:
                return a, b
    return None


def _apply_education_signal(
    text: str,
    profile: UserProfile,
    fit_reasons: list[str],
    concerns: list[str],
    missing: list[str],
    signals: list[ScoreSignal],
) -> int:
    education = profile.education_level.lower()
    hierarchy = {
        "high school": 1,
        "secondary": 1,
        "undergraduate": 2,
        "bachelor": 2,
        "graduate": 3,
        "master": 3,
        "phd": 4,
        "doctorate": 4,
    }
    required_level = max((level for term, level in hierarchy.items() if term in text), default=0)
    profile_level = max((level for term, level in hierarchy.items() if term in education), default=0)

    if required_level and profile_level and profile_level >= required_level:
        fit_reasons.append("The education level appears to meet or exceed the visible requirement.")
        signals.append(_signal("Education level", "positive", "The profile education aligns with the stated level."))
        return 8
    if required_level and profile_level and profile_level < required_level:
        concerns.append("The stated education requirement may be above the current profile level.")
        missing.append("Check whether current students or equivalent experience are accepted.")
        signals.append(_signal("Education level", "negative", "The visible education requirement may be higher."))
        return -14
    if any(term in text for term in education.split()):
        fit_reasons.append("The education wording in the profile appears in the opportunity text.")
        signals.append(_signal("Education level", "positive", "Education wording overlaps with the opportunity."))
        return 5

    signals.append(_signal("Education level", "neutral", "Education fit needs manual verification."))
    return 0


def _apply_field_signal(
    text: str,
    profile: UserProfile,
    fit_reasons: list[str],
    concerns: list[str],
    signals: list[ScoreSignal],
) -> int:
    terms = _meaningful_terms(profile.field_of_interest)
    matches = [term for term in terms if term in text]
    if matches:
        fit_reasons.append(f"The field of interest overlaps with the opportunity: {', '.join(matches[:3])}.")
        signals.append(_signal("Field match", "positive", "The opportunity matches the user's interest area."))
        return min(12, 5 + len(matches) * 3)

    concerns.append("The opportunity does not clearly mention the user's field of interest.")
    signals.append(_signal("Field match", "neutral", "The field match is not explicit."))
    return -4


def _apply_skill_signal(
    text: str,
    profile: UserProfile,
    fit_reasons: list[str],
    concerns: list[str],
    missing: list[str],
    signals: list[ScoreSignal],
) -> int:
    skills = [skill.lower() for skill in profile.skills]
    matches = [skill for skill in skills if skill and skill in text]
    visible_requirements = [
        skill
        for skill in [
            "python",
            "excel",
            "google sheets",
            "data cleaning",
            "research",
            "communication",
            "portfolio",
            "github",
            "project management",
            "design",
            "english",
            "arabic",
        ]
        if skill in text
    ]
    missing_skills = [skill for skill in visible_requirements if skill not in " ".join(skills)]

    if matches:
        fit_reasons.append(f"Listed skills match visible requirements: {', '.join(matches[:4])}.")
    if missing_skills:
        missing.append(f"Evidence may be needed for: {', '.join(missing_skills[:4])}.")
        concerns.append("Some visible skill requirements are not clearly covered by the profile.")

    if matches and not missing_skills:
        signals.append(_signal("Skills", "positive", "Profile skills line up well with visible requirements."))
        return min(15, 5 + len(matches) * 3)
    if matches:
        signals.append(_signal("Skills", "neutral", "There is partial skills overlap."))
        return 5
    if visible_requirements:
        signals.append(_signal("Skills", "negative", "Visible skills are not present in the profile."))
        return -12

    signals.append(_signal("Skills", "neutral", "No specific skills were detected in the opportunity text."))
    return 0


def _apply_language_signal(
    text: str,
    profile: UserProfile,
    fit_reasons: list[str],
    concerns: list[str],
    missing: list[str],
    signals: list[ScoreSignal],
) -> int:
    language = profile.language_level.lower()
    if "english" not in text:
        signals.append(_signal("Language", "neutral", "No explicit English requirement was detected."))
        return 0
    if any(level in language for level in ["fluent", "advanced", "c1", "c2", "professional", "upper"]):
        fit_reasons.append("The English level appears strong enough for the visible requirement.")
        signals.append(_signal("Language", "positive", "English requirement appears covered."))
        return 8
    if any(level in language for level in ["intermediate", "b1", "b2"]):
        fit_reasons.append("The English level may be sufficient, depending on required proof.")
        missing.append("Check whether an English certificate or proof is required.")
        signals.append(_signal("Language", "neutral", "English may be sufficient but proof could be needed."))
        return 3

    concerns.append("The opportunity mentions English, but the profile language level may be below requirement.")
    missing.append("Improve or document English proficiency before applying.")
    signals.append(_signal("Language", "negative", "English requirement may be a barrier."))
    return -12


def _apply_document_signal(
    text: str,
    profile: UserProfile,
    fit_reasons: list[str],
    missing: list[str],
    signals: list[ScoreSignal],
) -> int:
    available = " ".join(doc.lower() for doc in profile.available_documents)
    document_map = {
        "CV or resume": ["cv", "resume"],
        "Transcript": ["transcript"],
        "Passport": ["passport"],
        "Motivation letter": ["motivation letter", "statement of interest"],
        "Recommendation letter": ["recommendation"],
        "English proof": ["english certificate", "proof of english", "english level"],
        "Portfolio or GitHub": ["portfolio", "github"],
        "Project idea": ["project idea"],
    }

    required = [
        label
        for label, keywords in document_map.items()
        if any(keyword in text for keyword in keywords)
    ]
    missing_docs = [
        label
        for label, keywords in document_map.items()
        if label in required and not any(keyword in available for keyword in keywords)
    ]

    if required and not missing_docs:
        fit_reasons.append("The available documents appear to cover the visible application requirements.")
        signals.append(_signal("Documents", "positive", "Required documents appear ready."))
        return 10
    if missing_docs:
        missing.append(f"Prepare missing document(s): {', '.join(missing_docs[:5])}.")
        signals.append(_signal("Documents", "negative", "Some visible documents are missing."))
        return -len(missing_docs) * 3

    signals.append(_signal("Documents", "neutral", "Document requirements are not fully visible."))
    return 0


def _apply_travel_signal(
    text: str,
    profile: UserProfile,
    fit_reasons: list[str],
    concerns: list[str],
    missing: list[str],
    signals: list[ScoreSignal],
) -> int:
    travel_terms = ["travel", "relocate", "in-person", "onsite", "visa", "flight", "demo day"]
    needs_travel = any(term in text for term in travel_terms)
    if not needs_travel:
        signals.append(_signal("Travel", "neutral", "No travel requirement was detected."))
        return 0
    if profile.can_travel:
        fit_reasons.append("Travel or relocation requirements appear manageable for the profile.")
        signals.append(_signal("Travel", "positive", "The user can travel if required."))
        return 5

    concerns.append("The opportunity may require travel, relocation, or in-person attendance.")
    missing.append("Clarify remote participation, visa support, or travel funding.")
    signals.append(_signal("Travel", "negative", "Travel may be a barrier."))
    return -12


def _apply_funding_signal(
    text: str,
    profile: UserProfile,
    fit_reasons: list[str],
    concerns: list[str],
    signals: list[ScoreSignal],
) -> int:
    fully_funded_terms = ["fully funded", "covers tuition", "stipend", "paid", "travel support"]
    limited_terms = ["unpaid", "self-funded", "partial travel", "partial funding", "accommodation is not guaranteed"]
    if profile.needs_funding and any(term in text for term in fully_funded_terms):
        fit_reasons.append("The opportunity includes funding or stipend language that may support the applicant's needs.")
        signals.append(_signal("Funding", "positive", "Funding language is visible."))
        return 8
    if profile.needs_funding and any(term in text for term in limited_terms):
        concerns.append("Funding may be incomplete for the user's stated needs.")
        signals.append(_signal("Funding", "negative", "Funding appears partial or uncertain."))
        return -10
    if not profile.needs_funding:
        signals.append(_signal("Funding", "neutral", "Funding is less critical for this profile."))
        return 0
    signals.append(_signal("Funding", "neutral", "Funding coverage needs verification."))
    return -2


def _meaningful_terms(value: str) -> list[str]:
    stopwords = {"and", "or", "of", "the", "for", "in", "to", "with"}
    terms = re.split(r"[,/;| ]+", value.lower())
    return [term for term in terms if len(term) > 2 and term not in stopwords]


def _detect_red_flags(text: str, opportunity: Opportunity | None) -> list[str]:
    flags: list[str] = []
    checks = [
        (["application fee", "processing fee", "pay", "payment receipt", "bank transfer"], "Payment or fee language appears before full verification."),
        (["gmail.com", "yahoo.com", "hotmail.com"], "Application uses a personal email domain instead of an official domain."),
        (["whatsapp"], "Application or payment flow depends on WhatsApp."),
        (["guaranteed visa", "guaranteed scholarship", "guaranteed certificate", "100% guaranteed"], "The text uses guarantee language that should be verified carefully."),
        (["immediate payment", "limited seats", "urgent payment"], "The text uses urgency pressure around payment or seats."),
        (["does not list", "no physical address", "no official", "missing details"], "Organization or program details appear incomplete."),
        (["passport copy", "passport scan"], "Sensitive identity documents are requested; verify the official source first."),
    ]
    for terms, message in checks:
        if any(term in text for term in terms):
            flags.append(message)

    if not _extract_deadline(opportunity, text):
        flags.append("No clear deadline was found; verify the official timeline before acting.")
    return flags


def _risk_level(flags: list[str], opportunity: Opportunity | None) -> str:
    if opportunity and opportunity.risk_hint == "High":
        return "High"
    if len(flags) >= 3:
        return "High"
    if flags or (opportunity and opportunity.risk_hint == "Medium"):
        return "Medium"
    return "Low"


def _extract_deadline(opportunity: Opportunity | None, text: str) -> date | None:
    if opportunity and opportunity.deadline:
        parsed = _parse_date(opportunity.deadline)
        if parsed:
            return parsed

    candidates = re.findall(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}/\d{1,2}/\d{4}\b", text)
    for candidate in candidates:
        parsed = _parse_date(candidate)
        if parsed:
            return parsed

    month_pattern = (
        r"\b(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|"
        r"jul(?:y)?|aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
        r"\s+\d{1,2},?\s+\d{4}\b"
    )
    month_match = re.search(month_pattern, text, flags=re.IGNORECASE)
    if month_match:
        return _parse_date(month_match.group(0))
    return None


def _parse_date(value: str) -> date | None:
    formats = ["%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%B %d, %Y", "%B %d %Y", "%b %d, %Y", "%b %d %Y"]
    for fmt in formats:
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    return None


def _deadline_analysis(deadline_date: date | None, text: str) -> tuple[str, str, int]:
    if not deadline_date:
        return "Unknown", "No clear deadline was detected. Treat timing as a verification task before investing effort.", -4

    today = date.today()
    days_left = (deadline_date - today).days
    if days_left < 0:
        return "High", f"The visible deadline ({deadline_date.isoformat()}) appears to have passed.", -30
    if days_left <= 14:
        return "High", f"The deadline is {deadline_date.isoformat()}, about {days_left} day(s) away. Act immediately.", -3
    if days_left <= 45:
        return "Medium", f"The deadline is {deadline_date.isoformat()}, about {days_left} day(s) away. Start this week.", 0
    return "Low", f"The deadline is {deadline_date.isoformat()}, about {days_left} day(s) away. There is time to prepare carefully.", 3


def _decision_from(score: int, risk_level: str, deadline_analysis: str) -> str:
    if "appears to have passed" in deadline_analysis:
        return "Not Recommended"
    if risk_level == "High":
        return "Not Recommended"
    if score >= 74:
        return "Apply"
    if score >= 50:
        return "Maybe Apply"
    return "Not Recommended"


def _confidence(text: str, profile: UserProfile, opportunity: Opportunity | None, flags: list[str]) -> int:
    profile_completeness = sum(
        bool(value)
        for value in [
            profile.country_region,
            profile.age,
            profile.education_level,
            profile.field_of_interest,
            profile.skills,
            profile.language_level,
            profile.available_documents,
            profile.timeline_availability,
        ]
    )
    score = 48 + profile_completeness * 4
    if len(text) > 1000:
        score += 12
    elif len(text) > 500:
        score += 7
    if opportunity:
        score += 8
    if flags:
        score += min(8, len(flags) * 2)
    return max(45, min(92, score))


def _application_checklist(text: str, missing: list[str]) -> list[str]:
    checklist = [
        "Open the official opportunity page and verify the provider, deadline, and application route.",
        "Confirm eligibility details against the official criteria.",
    ]
    if "cv" in text or "resume" in text:
        checklist.append("Update the CV or resume for this opportunity.")
    if "motivation" in text or "statement of interest" in text:
        checklist.append("Draft a tailored motivation letter or statement of interest.")
    if "transcript" in text:
        checklist.append("Prepare transcript copies in the requested format.")
    if "passport" in text:
        checklist.append("Check whether passport submission is required at this stage.")
    if "recommendation" in text:
        checklist.append("Ask recommenders early and share the opportunity brief.")
    if "portfolio" in text or "github" in text:
        checklist.append("Prepare a portfolio or GitHub link with relevant examples.")
    checklist.extend(item for item in missing if len(item) < 130)
    checklist.append("Save evidence of official submission and confirmation emails.")
    return _dedupe(checklist)


def _action_plan(decision: str, risk_level: str, urgency: str) -> list[str]:
    if risk_level == "High":
        return [
            "Pause before sharing documents or payment details.",
            "Verify the organization through official websites, partners, and public registrations.",
            "Proceed only if the opportunity can be confirmed through a trusted official channel.",
        ]
    if decision == "Apply":
        return [
            "Block focused time to complete the application package.",
            "Tailor the CV and motivation content to the opportunity's goals.",
            "Submit early enough to avoid deadline or portal issues.",
        ]
    if urgency == "High":
        return [
            "Decide within 24 hours whether the missing requirements can be solved.",
            "Prioritize the highest-effort document first.",
            "Submit only after confirming the official deadline and route.",
        ]
    return [
        "Clarify the missing requirements before investing major effort.",
        "Prepare the documents that are most likely to affect eligibility.",
        "Re-run the analysis after updating the profile or opportunity text.",
    ]


def _next_steps(decision: str, risk_level: str) -> list[str]:
    if risk_level == "High":
        return [
            "Search for an official domain, named staff, partner announcements, and independent references.",
            "Do not pay fees or send sensitive documents until legitimacy is verified.",
        ]
    if decision == "Apply":
        return [
            "Open the official application portal and create a document checklist.",
            "Ask a mentor or peer to review the motivation letter before submission.",
        ]
    if decision == "Maybe Apply":
        return [
            "Resolve missing requirements and compare effort against the expected benefit.",
            "Contact the provider with one concise eligibility question if details are unclear.",
        ]
    return [
        "Look for a better-matched opportunity with clearer eligibility and lower friction.",
        "Use this analysis to identify skills or documents to prepare for future applications.",
    ]


def _ensure_signals(signals: list[ScoreSignal], risk_level: str, urgency: str) -> list[ScoreSignal]:
    signals.append(_signal("Risk", "negative" if risk_level == "High" else "neutral", f"Potential risk level: {risk_level}."))
    signals.append(_signal("Deadline", "negative" if urgency == "High" else "neutral", f"Deadline urgency: {urgency}."))
    return signals[:8]


def _signal(label: str, impact: str, detail: str) -> ScoreSignal:
    return ScoreSignal(label=label, impact=impact, detail=detail)


def _dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    output: list[str] = []
    for item in items:
        key = item.lower()
        if key not in seen:
            seen.add(key)
            output.append(item)
    return output

