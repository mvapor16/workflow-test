"""Accessibility & Inclusion Auditor agent.

Reviews all materials for:
- Universal Design for Learning (UDL) principles
- Accessibility compliance (alt-text guidance, reading level, etc.)
- Inclusive language and representation
- Bias detection

Runs in parallel with the Pedagogy Reviewer. Can also escalate to
trigger a revision loop.
"""

from __future__ import annotations

import json

from langchain_core.messages import SystemMessage, HumanMessage

from learning_designer.state import ReviewFinding, WorkflowState
from learning_designer.utils.llm import get_llm

SYSTEM_PROMPT = """\
You are an expert Accessibility and Inclusion Auditor for educational \
materials. Review the provided course materials for accessibility and \
inclusivity.

Check:
1. UDL principles — multiple means of engagement, representation, and \
action/expression
2. Reading level appropriateness for the target audience
3. Inclusive language — avoid jargon, bias, stereotypes
4. Accessibility — guidance for alt-text, captions, screen-reader \
compatibility
5. Cultural sensitivity — diverse examples and perspectives

Return a JSON object with:
- "findings": list of objects with:
  - "severity": "info" | "warning" | "critical"
  - "target": which module/content the finding refers to
  - "description": what the issue is
  - "suggestion": how to fix it
- "revision_needed": boolean — true if any finding is "critical"

Return ONLY valid JSON, no markdown fences or extra text.\
"""


def accessibility_auditor(state: WorkflowState) -> dict:
    """Audit materials for accessibility and inclusion."""
    llm = get_llm(temperature=0.2)

    profile = state.get("learner_profile")
    contents = state.get("lesson_contents", [])
    assessments = state.get("assessments", [])

    profile_text = profile.model_dump_json(indent=2) if profile else "{}"
    contents_text = json.dumps([lc.model_dump() for lc in contents], indent=2)
    assess_text = json.dumps([a.model_dump() for a in assessments], indent=2)

    user_msg = (
        f"Learner Profile:\n{profile_text}\n\n"
        f"Lesson Contents:\n{contents_text}\n\n"
        f"Assessments:\n{assess_text}"
    )

    response = llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_msg),
    ])

    data = json.loads(response.content)

    findings = [
        ReviewFinding(agent="accessibility_auditor", **f)
        for f in data.get("findings", [])
    ]

    # If either reviewer flags revision_needed, the OR logic in the
    # convergence gate will catch it.
    return {
        "review_findings": findings,
        "revision_needed": data.get("revision_needed", False),
    }
