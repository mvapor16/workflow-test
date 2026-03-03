"""Shared workflow state for the learning designer multi-agent system.

The state flows through all agents and accumulates their outputs.
Each agent reads what it needs and writes its own section.
"""

from __future__ import annotations

import operator
from typing import Annotated, Literal

from pydantic import BaseModel, Field
from typing_extensions import TypedDict


# ---------------------------------------------------------------------------
# Pydantic models for structured agent outputs
# ---------------------------------------------------------------------------


class LearnerProfile(BaseModel):
    """Audience description produced by the Needs Analyst."""

    audience: str = ""
    skill_level: Literal["beginner", "intermediate", "advanced"] = "beginner"
    prerequisites: list[str] = Field(default_factory=list)
    learning_context: str = ""


class LearningObjective(BaseModel):
    """A single measurable learning objective."""

    id: str = ""
    description: str = ""
    bloom_level: str = ""  # e.g. "Apply", "Analyze"


class Module(BaseModel):
    """A curriculum module produced by the Curriculum Architect."""

    id: str = ""
    title: str = ""
    objective_ids: list[str] = Field(default_factory=list)
    topics: list[str] = Field(default_factory=list)
    sequence_order: int = 0


class LessonContent(BaseModel):
    """Content for a single module, produced by the Content Creator."""

    module_id: str = ""
    body: str = ""
    examples: list[str] = Field(default_factory=list)
    exercises: list[str] = Field(default_factory=list)


class AssessmentItem(BaseModel):
    """An assessment item linked to one or more objectives."""

    id: str = ""
    objective_ids: list[str] = Field(default_factory=list)
    question: str = ""
    answer_key: str = ""
    rubric: str = ""


class ReviewFinding(BaseModel):
    """A finding from the Pedagogy Reviewer or Accessibility Auditor."""

    agent: str = ""
    severity: Literal["info", "warning", "critical"] = "info"
    target: str = ""  # which module/content the finding refers to
    description: str = ""
    suggestion: str = ""


class QACheckResult(BaseModel):
    """Result of a single QA check."""

    check_name: str = ""
    passed: bool = True
    details: str = ""


# ---------------------------------------------------------------------------
# Graph state — the single TypedDict shared across all nodes
# ---------------------------------------------------------------------------


def _merge_lists(left: list, right: list) -> list:
    """Reducer that appends new items to an existing list."""
    return left + right


class WorkflowState(TypedDict, total=False):
    """Top-level state flowing through the LangGraph workflow.

    Fields use Annotated reducers so that parallel branches can each
    *append* to list fields without overwriting each other.
    """

    # --- Input ---
    topic: str  # user-supplied topic / course request
    constraints: str  # any additional constraints from the user

    # --- Needs Analyst output ---
    learner_profile: LearnerProfile
    objectives: Annotated[list[LearningObjective], _merge_lists]

    # --- Curriculum Architect output ---
    modules: Annotated[list[Module], _merge_lists]

    # --- Content Creator output ---
    lesson_contents: Annotated[list[LessonContent], _merge_lists]

    # --- Assessment Designer output ---
    assessments: Annotated[list[AssessmentItem], _merge_lists]

    # --- Pedagogy Reviewer + Accessibility Auditor ---
    review_findings: Annotated[list[ReviewFinding], _merge_lists]

    # --- QA ---
    qa_results: Annotated[list[QACheckResult], _merge_lists]

    # --- Control flow flags ---
    revision_needed: bool  # set by reviewers; triggers loop-back
    revision_count: int  # guards against infinite loops
    max_revisions: int  # configurable cap (default 2)
    skip_scaffolding: bool  # set by needs analyst for advanced audiences
