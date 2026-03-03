"""Pedagogy Reviewer agent — evaluates instructional quality.

Checks for:
- Bloom's taxonomy alignment between objectives and content
- Appropriate cognitive load and scaffolding
- Engagement and active learning opportunities
- Assessment-objective alignment

Can trigger a revision loop by setting revision_needed = True.
"""

from __future__ import annotations

import json

from langchain_core.messages import SystemMessage, HumanMessage

from learning_designer.state import ReviewFinding, WorkflowState
from learning_designer.utils.llm import get_llm

SYSTEM_PROMPT = """\
You are an expert Pedagogy Reviewer. Evaluate the provided course materials \
(objectives, modules, lesson content, assessments) for instructional quality.

Check:
1. Bloom's taxonomy alignment — do activities match the stated cognitive level?
2. Cognitive load — is complexity appropriate and well-scaffolded?
3. Active learning — are there enough opportunities for practice?
4. Assessment alignment — do assessments actually measure the objectives?
5. Logical sequencing — does the module order make sense?

Return a JSON object with:
- "findings": list of objects with:
  - "severity": "info" | "warning" | "critical"
  - "target": which module/objective/assessment the finding refers to
  - "description": what the issue is
  - "suggestion": how to fix it
- "revision_needed": boolean — true if any finding is "critical"

Return ONLY valid JSON, no markdown fences or extra text.\
"""


def pedagogy_reviewer(state: WorkflowState) -> dict:
    """Review content for pedagogical soundness."""
    llm = get_llm(temperature=0.2)

    objectives = state.get("objectives", [])
    modules = state.get("modules", [])
    contents = state.get("lesson_contents", [])
    assessments = state.get("assessments", [])

    user_msg = (
        f"Objectives:\n{json.dumps([o.model_dump() for o in objectives], indent=2)}\n\n"
        f"Modules:\n{json.dumps([m.model_dump() for m in modules], indent=2)}\n\n"
        f"Lesson Contents:\n{json.dumps([lc.model_dump() for lc in contents], indent=2)}\n\n"
        f"Assessments:\n{json.dumps([a.model_dump() for a in assessments], indent=2)}"
    )

    response = llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_msg),
    ])

    data = json.loads(response.content)

    findings = [
        ReviewFinding(agent="pedagogy_reviewer", **f)
        for f in data.get("findings", [])
    ]

    return {
        "review_findings": findings,
        "revision_needed": data.get("revision_needed", False),
    }
