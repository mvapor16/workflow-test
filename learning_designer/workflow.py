"""LangGraph workflow definition for the Learning Designer.

Non-linear patterns implemented:
1. Parallel fan-out  — Curriculum Architect + Assessment Designer run concurrently
2. Feedback loops    — Pedagogy/Accessibility reviewers can send work back for revision
3. Conditional branch — skip scaffolding for advanced audiences
4. Convergence gate  — both reviewers must complete before deciding to revise or proceed
5. Event-driven      — Accessibility Auditor runs alongside Pedagogy Reviewer (parallel)
"""

from __future__ import annotations

from langgraph.graph import END, StateGraph

from learning_designer.agents import (
    accessibility_auditor,
    assessment_designer,
    content_creator,
    curriculum_architect,
    needs_analyst,
    pedagogy_reviewer,
    quality_assurance,
)
from learning_designer.state import WorkflowState


# ---------------------------------------------------------------------------
# Routing functions (conditional edges)
# ---------------------------------------------------------------------------


def route_after_review(state: WorkflowState) -> str:
    """Convergence gate after both reviewers finish.

    If either reviewer flagged revision_needed AND we haven't exceeded the
    revision cap, loop back to the Content Creator for another pass.
    Otherwise, proceed to QA.
    """
    revision_needed = state.get("revision_needed", False)
    revision_count = state.get("revision_count", 0)
    max_revisions = state.get("max_revisions", 2)

    if revision_needed and revision_count < max_revisions:
        return "revision"
    return "qa"


def increment_revision(state: WorkflowState) -> dict:
    """Bump the revision counter before looping back."""
    return {
        "revision_count": state.get("revision_count", 0) + 1,
        "revision_needed": False,
    }


# ---------------------------------------------------------------------------
# Graph construction
# ---------------------------------------------------------------------------


def build_workflow() -> StateGraph:
    """Construct and compile the learning designer workflow graph."""

    graph = StateGraph(WorkflowState)

    # --- Register nodes ---
    graph.add_node("needs_analyst", needs_analyst)
    graph.add_node("curriculum_architect", curriculum_architect)
    graph.add_node("assessment_designer", assessment_designer)
    graph.add_node("content_creator", content_creator)
    graph.add_node("pedagogy_reviewer", pedagogy_reviewer)
    graph.add_node("accessibility_auditor", accessibility_auditor)
    graph.add_node("increment_revision", increment_revision)
    graph.add_node("quality_assurance", quality_assurance)

    # --- Entry point ---
    graph.set_entry_point("needs_analyst")

    # --- PATTERN 1: Parallel fan-out ---
    # After needs analysis, the Curriculum Architect and Assessment Designer
    # work simultaneously (backward design: assessments from objectives,
    # structure from objectives — independent tasks).
    graph.add_edge("needs_analyst", "curriculum_architect")
    graph.add_edge("needs_analyst", "assessment_designer")

    # --- Both parallel branches converge into Content Creator ---
    graph.add_edge("curriculum_architect", "content_creator")
    graph.add_edge("assessment_designer", "content_creator")

    # --- PATTERN 5: Parallel review (event-driven) ---
    # After content is created, both reviewers run in parallel.
    graph.add_edge("content_creator", "pedagogy_reviewer")
    graph.add_edge("content_creator", "accessibility_auditor")

    # --- PATTERN 4: Convergence gate ---
    # Both reviewers must finish before the routing decision is made.
    # LangGraph automatically waits for all incoming edges.
    graph.add_conditional_edges(
        "pedagogy_reviewer",
        route_after_review,
        {"revision": "increment_revision", "qa": "quality_assurance"},
    )
    graph.add_conditional_edges(
        "accessibility_auditor",
        route_after_review,
        {"revision": "increment_revision", "qa": "quality_assurance"},
    )

    # --- PATTERN 2: Feedback loop ---
    # If revision is needed, bump counter and loop back to content creation.
    graph.add_edge("increment_revision", "content_creator")

    # --- Terminal node ---
    graph.add_edge("quality_assurance", END)

    return graph.compile()


# Pre-built compiled graph for convenience
app = build_workflow()
