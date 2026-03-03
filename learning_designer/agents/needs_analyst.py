"""Needs Analyst agent — first node in the workflow.

Analyzes the user's topic and produces:
- A learner profile (audience, skill level, prerequisites)
- A set of measurable learning objectives
- A flag indicating whether introductory scaffolding can be skipped
"""

from __future__ import annotations

import json

from langchain_core.messages import SystemMessage, HumanMessage

from learning_designer.state import (
    LearnerProfile,
    LearningObjective,
    WorkflowState,
)
from learning_designer.utils.llm import get_llm

SYSTEM_PROMPT = """\
You are an expert Learning Needs Analyst. Given a course topic and optional \
constraints, you will produce a JSON object with these keys:

1. "learner_profile" — object with:
   - "audience": who the learners are
   - "skill_level": one of "beginner", "intermediate", "advanced"
   - "prerequisites": list of prerequisite skills/knowledge
   - "learning_context": where/how learners will apply this knowledge

2. "objectives" — list of objects, each with:
   - "id": short identifier like "OBJ-1"
   - "description": a measurable learning objective (use action verbs)
   - "bloom_level": the Bloom's taxonomy level (Remember, Understand, Apply, \
Analyze, Evaluate, Create)

3. "skip_scaffolding" — boolean, true if the audience is advanced and basic \
introductions can be omitted.

Return ONLY valid JSON, no markdown fences or extra text.\
"""


def needs_analyst(state: WorkflowState) -> dict:
    """Analyze learning needs and produce objectives."""
    llm = get_llm(temperature=0.3)

    topic = state.get("topic", "")
    constraints = state.get("constraints", "")

    user_msg = f"Topic: {topic}"
    if constraints:
        user_msg += f"\nConstraints: {constraints}"

    response = llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_msg),
    ])

    data = json.loads(response.content)

    learner_profile = LearnerProfile(**data["learner_profile"])
    objectives = [LearningObjective(**obj) for obj in data["objectives"]]

    return {
        "learner_profile": learner_profile,
        "objectives": objectives,
        "skip_scaffolding": data.get("skip_scaffolding", False),
        "revision_needed": False,
        "revision_count": state.get("revision_count", 0),
        "max_revisions": state.get("max_revisions", 2),
    }
