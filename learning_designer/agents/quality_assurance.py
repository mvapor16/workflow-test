"""Quality Assurance agent — final gate before output.

Performs consistency and completeness checks:
- Every objective is covered by at least one module
- Every objective has at least one assessment
- Module sequencing is consistent
- No orphaned references
- Content length / depth is reasonable
"""

from __future__ import annotations

import json

from langchain_core.messages import SystemMessage, HumanMessage

from learning_designer.state import QACheckResult, WorkflowState
from learning_designer.utils.llm import get_llm

SYSTEM_PROMPT = """\
You are a Quality Assurance specialist for educational course design. \
Perform the following checks on the complete course package and return results.

Checks to perform:
1. "objective_coverage" — every objective ID appears in at least one module's \
objective_ids
2. "assessment_coverage" — every objective ID is measured by at least one \
assessment
3. "module_sequencing" — sequence_order values are unique and contiguous
4. "content_completeness" — every module has corresponding lesson content
5. "cross_reference_integrity" — no dangling IDs (module refs to objectives \
that don't exist, etc.)

Return a JSON object with a single key "qa_results" containing a list:
- "check_name": name of the check
- "passed": boolean
- "details": explanation (especially if failed)

Return ONLY valid JSON, no markdown fences or extra text.\
"""


def quality_assurance(state: WorkflowState) -> dict:
    """Run QA checks on the complete course package."""
    llm = get_llm(temperature=0.1)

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
    qa_results = [QACheckResult(**r) for r in data["qa_results"]]

    return {"qa_results": qa_results}
