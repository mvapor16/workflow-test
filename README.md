# Learning Designer — Multi-Agent Workflow

A non-linear, multi-agent system for designing educational courses, powered by
[LangGraph](https://github.com/langchain-ai/langgraph) and Claude.

## Architecture

Seven specialized agents collaborate through a non-linear workflow:

```
                    ┌─────────────────┐
                    │  Needs Analyst   │
                    └────────┬────────┘
                             │
              ┌──────────────┴──────────────┐
              ▼                             ▼
     ┌────────────────┐          ┌──────────────────┐
     │   Curriculum   │          │   Assessment     │
     │   Architect    │          │   Designer       │
     └───────┬────────┘          └────────┬─────────┘
             │                            │
             └──────────┬─────────────────┘
                        ▼
               ┌────────────────┐
               │    Content     │ ◄─── revision loop
               │    Creator     │
               └───┬────────┬───┘
                   │        │
                   ▼        ▼
          ┌──────────┐  ┌───────────────┐
          │ Pedagogy │  │ Accessibility │
          │ Reviewer │  │ Auditor       │
          └────┬─────┘  └───────┬───────┘
               │                │
               └──────┬─────────┘
                      ▼
              ┌──────────────┐
              │  Convergence │──── revision needed?
              │    Gate      │        │
              └──────┬───────┘   yes: loop back to
                     │               Content Creator
                no   ▼
              ┌──────────────┐
              │     QA       │
              └──────┬───────┘
                     ▼
              ┌──────────────┐
              │ Final Output │
              └──────────────┘
```

### Non-Linear Patterns

| Pattern | Where | Description |
|---------|-------|-------------|
| **Parallel fan-out** | After Needs Analyst | Curriculum Architect and Assessment Designer run concurrently (backward design) |
| **Feedback loop** | After review | Content Creator is re-invoked if reviewers find critical issues |
| **Conditional branching** | Needs Analyst | Advanced audiences skip introductory scaffolding modules |
| **Convergence gate** | After reviewers | Both Pedagogy Reviewer and Accessibility Auditor must complete before deciding next step |
| **Parallel review** | After Content Creator | Both reviewers execute simultaneously |

### Agents

| Agent | Responsibility |
|-------|---------------|
| **Needs Analyst** | Analyzes topic, defines audience profile and measurable learning objectives |
| **Curriculum Architect** | Structures modules, sequences topics, maps objectives to modules |
| **Assessment Designer** | Creates assessments aligned directly to objectives (backward design) |
| **Content Creator** | Generates lesson content, examples, and exercises for each module |
| **Pedagogy Reviewer** | Evaluates Bloom's alignment, cognitive load, scaffolding, active learning |
| **Accessibility Auditor** | Checks UDL principles, inclusive language, accessibility compliance |
| **Quality Assurance** | Validates coverage, cross-references, sequencing, and completeness |

## Setup

```bash
# Install dependencies
pip install -e .

# Set your API key
export ANTHROPIC_API_KEY="your-key-here"

# Optionally override the model
export LEARNING_DESIGNER_MODEL="claude-sonnet-4-20250514"
```

## Usage

```bash
# Basic usage
learning-designer "Introduction to Machine Learning"

# With constraints
learning-designer "Python for Data Science" \
    --constraints "4 modules max, beginner audience, 6-hour course"

# Save output to file
learning-designer "Web Development Fundamentals" --output course.json

# Limit revision loops
learning-designer "Advanced Statistics" --max-revisions 1
```

## Project Structure

```
learning_designer/
├── __init__.py
├── main.py                  # CLI entry point
├── state.py                 # Shared workflow state (TypedDict + Pydantic models)
├── workflow.py              # LangGraph graph definition
├── agents/
│   ├── __init__.py
│   ├── needs_analyst.py     # Audience & objectives analysis
│   ├── curriculum_architect.py  # Module structure design
│   ├── assessment_designer.py   # Assessment creation
│   ├── content_creator.py       # Lesson content generation
│   ├── pedagogy_reviewer.py     # Instructional quality review
│   ├── accessibility_auditor.py # Accessibility & inclusion audit
│   └── quality_assurance.py     # Final QA checks
└── utils/
    ├── __init__.py
    └── llm.py               # Shared LLM configuration
```