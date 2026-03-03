"""Curriculum Architect agent — structures the course into modules.

Runs in parallel with the Assessment Designer after the Needs Analyst.
Uses backward design: maps objectives → modules → topic sequences.
"""

from __future__ import annotations

import json

from langchain_core.messages import SystemMessage, HumanMessage

from learning_designer.state import Module, WorkflowState
from learning_designer.utils.llm import get_llm

SYSTEM_PROMPT = """\
You are an expert Curriculum Architect. Given a set of learning objectives, a \
learner profile, and an optional flag to skip scaffolding, you will design \
the course module structure.

Return a JSON object with a single key "modules" containing a list of objects:
- "id": short identifier like "MOD-1"
- "title": module title
- "objective_ids": list of objective IDs this module addresses
- "topics": ordered list of topic strings covered in this module
- "sequence_order": integer for the recommended order (1-based)

If skip_scaffolding is true, omit introductory/foundational modules and \
begin with intermediate or advanced content.

Return ONLY valid JSON, no markdown fences or extra text.\
"""


def curriculum_architect(state: WorkflowState) -> dict:
    """Design the module structure from objectives."""
    llm = get_llm(temperature=0.3)

    objectives = state.get("objectives", [])
    profile = state.get("learner_profile")
    skip = state.get("skip_scaffolding", False)

    obj_text = json.dumps([o.model_dump() for o in objectives], indent=2)
    profile_text = profile.model_dump_json(indent=2) if profile else "{}"

    user_msg = (
        f"Learning Objectives:\n{obj_text}\n\n"
        f"Learner Profile:\n{profile_text}\n\n"
        f"Skip scaffolding: {skip}"
    )

    response = llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_msg),
    ])

    data = json.loads(response.content)
    modules = [Module(**m) for m in data["modules"]]

    return {"modules": modules}
