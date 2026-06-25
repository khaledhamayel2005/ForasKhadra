from __future__ import annotations

import json
import logging
from typing import Any

from openai import OpenAI
from pydantic import ValidationError

from app.config import Settings
from app.fallback import RESPONSIBLE_NOTE, build_fallback_report
from app.models import AnalysisReport, Opportunity, UserProfile

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """
You are GreenLight AI, an opportunity decision assistant for young people using Foras Khadra.
Return only JSON that matches the provided schema.

Your task:
- Decide whether the user should Apply, Maybe Apply, or Not Recommended.
- Evaluate fit, eligibility, deadline urgency, and potential red flags.
- Be practical and specific, but do not make absolute legal, immigration, financial, or safety claims.
- Use careful language such as "potential red flags" and "things to verify".
- Encourage verification through official sources before applying.
- If details are unclear, say what needs verification rather than guessing.
- analysis_mode must be "ai".
""".strip()


class GreenLightAnalyzer:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._client = (
            OpenAI(
                api_key=settings.openai_api_key,
                timeout=settings.ai_timeout_seconds,
            )
            if settings.openai_api_key
            else None
        )

    def analyze(
        self,
        opportunity_text: str,
        profile: UserProfile,
        opportunity: Opportunity | None = None,
    ) -> AnalysisReport:
        if not self._client:
            return build_fallback_report(opportunity_text, profile, opportunity)

        try:
            return self._analyze_with_openai(opportunity_text, profile, opportunity)
        except Exception as exc:  # pragma: no cover - exercised only with live API failures
            logger.exception("AI analysis failed; returning fallback report.")
            return build_fallback_report(
                opportunity_text,
                profile,
                opportunity,
                reason=f"AI mode failed gracefully and returned demo fallback analysis: {exc.__class__.__name__}.",
            )

    def _analyze_with_openai(
        self,
        opportunity_text: str,
        profile: UserProfile,
        opportunity: Opportunity | None,
    ) -> AnalysisReport:
        payload = {
            "opportunity": {
                "source": "sample" if opportunity else "user_pasted",
                "metadata": opportunity.model_dump() if opportunity else None,
                "text": opportunity_text,
            },
            "user_profile": profile.model_dump(),
            "required_responsible_ai_note": RESPONSIBLE_NOTE,
        }

        response = self._client.responses.create(
            model=self.settings.openai_model,
            input=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
            ],
            text={
                "format": {
                    "type": "json_schema",
                    "name": "greenlight_analysis_report",
                    "strict": True,
                    "schema": AnalysisReport.model_json_schema(),
                }
            },
        )

        raw_text = getattr(response, "output_text", None) or _extract_response_text(response)
        if not raw_text:
            raise ValueError("OpenAI returned an empty response.")

        try:
            parsed = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            raise ValueError("OpenAI returned invalid JSON.") from exc

        try:
            report = AnalysisReport.model_validate(parsed)
        except ValidationError as exc:
            raise ValueError("OpenAI response did not match the report schema.") from exc

        if report.analysis_mode != "ai":
            report = report.model_copy(update={"analysis_mode": "ai"})
        return report


def _extract_response_text(response: Any) -> str | None:
    output = getattr(response, "output", None)
    if not output:
        return None

    chunks: list[str] = []
    for item in output:
        content = getattr(item, "content", None) or []
        for part in content:
            text = getattr(part, "text", None)
            if text:
                chunks.append(text)
    return "".join(chunks) if chunks else None

