from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


Decision = Literal["Apply", "Maybe Apply", "Not Recommended"]
UrgencyLevel = Literal["Low", "Medium", "High", "Unknown"]
RiskLevel = Literal["Low", "Medium", "High", "Unknown"]
AnalysisMode = Literal["ai", "demo-fallback"]
SignalImpact = Literal["positive", "neutral", "negative"]


class Opportunity(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    title: str
    provider: str
    opportunity_type: str
    country_or_region: str
    deadline: str | None = None
    summary: str
    description: str
    tags: list[str]
    risk_hint: RiskLevel = "Low"


class UserProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    country_region: str = Field(min_length=2, max_length=80)
    age: int = Field(ge=13, le=80)
    education_level: str = Field(min_length=2, max_length=80)
    field_of_interest: str = Field(min_length=2, max_length=120)
    skills: list[str] = Field(default_factory=list, max_length=20)
    language_level: str = Field(min_length=2, max_length=80)
    available_documents: list[str] = Field(default_factory=list, max_length=20)
    can_travel: bool
    needs_funding: bool
    timeline_availability: str = Field(min_length=2, max_length=160)
    notes: str | None = Field(default=None, max_length=600)

    @field_validator("skills", "available_documents", mode="before")
    @classmethod
    def normalize_list(cls, value: object) -> list[str]:
        if value is None:
            return []
        if isinstance(value, str):
            raw_items = value.split(",")
        elif isinstance(value, list):
            raw_items = value
        else:
            raise TypeError("Expected a list or comma-separated string.")

        return [str(item).strip() for item in raw_items if str(item).strip()]


class AnalyzeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    opportunity_id: str | None = Field(default=None, max_length=80)
    opportunity_text: str | None = Field(default=None, max_length=12000)
    profile: UserProfile

    @model_validator(mode="after")
    def require_opportunity_source(self) -> "AnalyzeRequest":
        has_id = bool(self.opportunity_id and self.opportunity_id.strip())
        has_text = bool(self.opportunity_text and self.opportunity_text.strip())
        if not has_id and not has_text:
            raise ValueError("Select a sample opportunity or paste opportunity text.")
        if has_text and len(self.opportunity_text.strip()) < 80:
            raise ValueError("Pasted opportunity text should be at least 80 characters.")
        return self


class ScoreSignal(BaseModel):
    model_config = ConfigDict(extra="forbid")

    label: str = Field(min_length=2, max_length=80)
    impact: SignalImpact
    detail: str = Field(min_length=2, max_length=240)


class AnalysisReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decision: Decision
    fit_score: int = Field(ge=0, le=100)
    confidence: int = Field(ge=0, le=100)
    urgency: UrgencyLevel
    risk_level: RiskLevel
    opportunity_summary: str = Field(min_length=20, max_length=900)
    eligibility_analysis: str = Field(min_length=20, max_length=1200)
    fit_reasons: list[str] = Field(min_length=1, max_length=8)
    concerns: list[str] = Field(min_length=1, max_length=8)
    missing_requirements: list[str] = Field(min_length=1, max_length=10)
    application_checklist: list[str] = Field(min_length=3, max_length=12)
    deadline_analysis: str = Field(min_length=10, max_length=600)
    potential_red_flags: list[str] = Field(min_length=1, max_length=10)
    action_plan: list[str] = Field(min_length=3, max_length=6)
    suggested_next_steps: list[str] = Field(min_length=2, max_length=8)
    score_breakdown: list[ScoreSignal] = Field(min_length=3, max_length=8)
    responsible_ai_note: str = Field(min_length=20, max_length=500)
    analysis_notes: str = Field(min_length=10, max_length=400)
    analysis_mode: AnalysisMode

