"""CLI entry point for the Learning Designer workflow."""

from __future__ import annotations

import argparse
import json
import sys

from learning_designer.state import WorkflowState
from learning_designer.workflow import app


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the multi-agent Learning Designer workflow",
    )
    parser.add_argument(
        "topic",
        help="The course topic or learning request",
    )
    parser.add_argument(
        "--constraints",
        default="",
        help="Additional constraints (e.g. 'max 4 modules', '2-hour course')",
    )
    parser.add_argument(
        "--max-revisions",
        type=int,
        default=2,
        help="Maximum revision loops before forcing output (default: 2)",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Write final state to a JSON file instead of stdout",
    )
    args = parser.parse_args()

    initial_state: WorkflowState = {
        "topic": args.topic,
        "constraints": args.constraints,
        "max_revisions": args.max_revisions,
        "revision_count": 0,
        "revision_needed": False,
        "skip_scaffolding": False,
    }

    print(f"Starting Learning Designer workflow for: {args.topic}")
    print("=" * 60)

    # Stream node executions so the user sees progress
    for event in app.stream(initial_state):
        for node_name, node_output in event.items():
            print(f"\n>>> Agent completed: {node_name}")
            if node_name == "needs_analyst":
                profile = node_output.get("learner_profile")
                objs = node_output.get("objectives", [])
                if profile:
                    print(f"    Audience: {profile.audience}")
                    print(f"    Skill level: {profile.skill_level}")
                print(f"    Objectives defined: {len(objs)}")
                if node_output.get("skip_scaffolding"):
                    print("    [Scaffolding will be skipped — advanced audience]")

            elif node_name == "curriculum_architect":
                mods = node_output.get("modules", [])
                print(f"    Modules designed: {len(mods)}")
                for m in mods:
                    print(f"      - {m.id}: {m.title}")

            elif node_name == "assessment_designer":
                items = node_output.get("assessments", [])
                print(f"    Assessment items created: {len(items)}")

            elif node_name == "content_creator":
                lessons = node_output.get("lesson_contents", [])
                print(f"    Lessons generated: {len(lessons)}")

            elif node_name in ("pedagogy_reviewer", "accessibility_auditor"):
                findings = node_output.get("review_findings", [])
                critical = sum(1 for f in findings if f.severity == "critical")
                warnings = sum(1 for f in findings if f.severity == "warning")
                print(f"    Findings: {len(findings)} "
                      f"(critical={critical}, warnings={warnings})")
                if node_output.get("revision_needed"):
                    print("    ** Revision requested **")

            elif node_name == "increment_revision":
                print(f"    Revision #{node_output.get('revision_count', '?')} "
                      "— looping back to Content Creator")

            elif node_name == "quality_assurance":
                results = node_output.get("qa_results", [])
                passed = sum(1 for r in results if r.passed)
                print(f"    QA checks: {passed}/{len(results)} passed")

    print("\n" + "=" * 60)
    print("Workflow complete.")

    # Retrieve the final state
    final_state = app.invoke(initial_state)

    if args.output:
        _write_output(final_state, args.output)
        print(f"Output written to {args.output}")
    else:
        print("\nFinal state summary available. Use --output <file.json> to save.")


def _write_output(state: dict, path: str) -> None:
    """Serialize the final state to a JSON file."""

    def _serialize(obj):
        if hasattr(obj, "model_dump"):
            return obj.model_dump()
        return str(obj)

    with open(path, "w") as f:
        json.dump(state, f, indent=2, default=_serialize)


if __name__ == "__main__":
    main()
