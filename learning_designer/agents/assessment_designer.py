"""Assessment Designer agent — creates assessments aligned to objectives.

Runs in parallel with the Curriculum Architect (backward design).
Produces assessment items directly from the learning objectives, before
lesson content is written, ensuring assessment-content alignment.
"""

from __future__ import annotations

import json

from langchain_core.messages import SystemMessage, HumanMessage

from learning_designer.state import AssessmentItem, WorkflowState
from learning_designer.utils.llm import get_llm

SYSTEM_PROMPT = """\
You are an expert Assessment Designer for educational courses. Given a set \
of learning objectives, create assessment items that measure whether each \
objective has been achieved.

Return a JSON object with a single key "assessments" containing a list:
- "id": short identifier like "ASSESS-1"
- "objective_ids": list of objective IDs this assessment measures
- "question": the assessment question or task description
- "answer_key": the expected answer or key points
- "rubric": brief grading rubric or criteria

Create at least one assessment per objective. Use varied question types \
(multiple choice, short answer, practical exercises, scenario-based).

Return ONLY valid JSON, no markdown fences or extra text.\
"""


def assessment_designer(state: WorkflowState) -> dict:
    """Design assessments from objectives (backward design)."""
    llm = get_llm(temperature=0.4)

    objectives = state.get("objectives", [])
    obj_text = json.dumps([o.model_dump() for o in objectives], indent=2)

    response = llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=f"Learning Objectives:\n{obj_text}"),
    ])

    data = json.loads(response.content)
    assessments = [AssessmentItem(**a) for a in data["assessments"]]

    return {"assessments": assessments}
