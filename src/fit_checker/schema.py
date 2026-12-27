"""The shape every checker must return, whether it uses AI or not."""

from typing import Literal

from pydantic import BaseModel, Field, model_validator


class Requirement(BaseModel):
    posting_quote: str = Field(description="The requirement, copied exactly from the posting.")
    status: Literal["supported", "not_shown"]
    evidence: list[str] = Field(
        description="Exact quotes from the resume. Empty when status is not_shown."
    )

    @model_validator(mode="after")
    def status_matches_evidence(self):
        """Reject contradictions, such as 'supported' with no quote."""
        if self.status == "supported" and not self.evidence:
            raise ValueError("a supported requirement needs at least one quote")
        if self.status == "not_shown" and self.evidence:
            raise ValueError("a not_shown requirement cannot have quotes")
        return self


class FitReport(BaseModel):
    requirements: list[Requirement]
