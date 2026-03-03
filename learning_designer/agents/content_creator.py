"""Content Creator agent — generates lesson content for each module.

Receives modules from the Curriculum Architect and assessments from the
Assessment Designer so that content is aligned to both structure and evaluation.
"""

from __future__ import annotations

import json

from langchain_core.messages import SystemMessage, HumanMessage

from learning_designer.state import LessonContent, WorkflowState
from learning_designer.utils.llm import get_llm

SYSTEM_PROMPT = """\
You are an expert Content Creator for educational courses. Given a list of \
course modules, learning objectives, existing assessments, and a learner \
profile, generate lesson content for each module.

For each module, produce:
- "module_id": the module ID
- "body": the main instructional text (clear, engaging, appropriate for the \
audience level)
- "examples": list of concrete examples that illustrate key concepts
- "exercises": list of practice exercises (distinct from formal assessments)

If there are review findings from a previous revision cycle, address them in \
your updated content.

Return a JSON object with a single key "lesson_contents" containing the list.

Return ONLY valid JSON, no markdown fences or extra text.\
"""


def content_creator(state: WorkflowState) -> dict:
    """Generate lesson content for each module."""
    llm = get_llm(temperature=0.5)

    modules = state.get("modules", [])
    objectives = state.get("objectives", [])
    assessments = state.get("assessments", [])
    profile = state.get("learner_profile")
    findings = state.get("review_findings", [])

    modules_text = json.dumps([m.model_dump() for m in modules], indent=2)
    obj_text = json.dumps([o.model_dump() for o in objectives], indent=2)
    assess_text = json.dumps([a.model_dump() for a in assessments], indent=2)
    profile_text = profile.model_dump_json(indent=2) if profile else "{}"
    findings_text = json.dumps([f.model_dump() for f in findings], indent=2)

    user_msg = (
        f"Modules:\n{modules_text}\n\n"
        f"Learning Objectives:\n{obj_text}\n\n"
        f"Assessments:\n{assess_text}\n\n"
        f"Learner Profile:\n{profile_text}\n\n"
        f"Previous Review Findings:\n{findings_text}"
    )

    response = llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_msg),
    ])

    data = json.loads(response.content)
    lesson_contents = [LessonContent(**lc) for lc in data["lesson_contents"]]

    return {"lesson_contents": lesson_contents}
