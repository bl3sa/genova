from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Source(BaseModel):
    name: str
    title: str
    url: str


class Explanation(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    description: str = Field(min_length=1, max_length=1000)
    advanced_description: str | None = Field(default=None, min_length=1, max_length=1600)


class GlossaryDetails(BaseModel):
    category: str
    mechanism: str
    example: str
    impact: str
    verification_notes: list[str]
    verification_sources: list[Source] = Field(default_factory=list)


class ExplorerResult(Explanation):
    query: str
    title: str
    type: Literal["concept", "gene"]
    explanation_kind: Literal["editorial", "ai", "source"]
    sources: list[Source]
    notice: str | None = None
    glossary: GlossaryDetails | None = None
    suggestion: str | None = None


class GlossaryResult(BaseModel):
    categories: list[str]
    entries: list[ExplorerResult]
    suggestion: str | None = None


@dataclass(frozen=True)
class Evidence:
    title: str
    type: Literal["concept", "gene"]
    source: Source
    kind: Literal["editorial", "source"]
    explanation: Explanation
    facts: str = ""
    notice: str | None = None

    def to_result(self, query: str) -> ExplorerResult:
        return ExplorerResult(
            query=query,
            title=self.title,
            type=self.type,
            **self.explanation.model_dump(),
            explanation_kind=self.kind,
            sources=[self.source],
            notice=self.notice,
        )
