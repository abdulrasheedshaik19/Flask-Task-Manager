# AI-assistant orchestration

The SDLC for this project is run by a CodeMie workflow, **Flask Task Manager - AI SDLC Capstone**
(project `abdulrasheed_shaik@epam.com`, mode Sequential, created 2026-12-22). The exported definition is in
`.codemie/workflow.yaml` (graph) and `.codemie/workflow.json` (metadata).

## Assistants

| Node | Assistant | Model |
|---|---|---|
| Ba_assistant, Requirement_assistant | BA Assistant | gpt-5-2-2025-12-11 |
| Plan_assistant | Planner Assistant | gpt-5-2-2025-12-11 |
| Design_assistant | Design Assistant | claude-sonnet-5-5 |
| Dev_assistant | Dev Assistant | gpt-5-2-2025-12-11 |
| Code_review_assistant | Code Review Assistant | gpt-5-2-2025-12-11 |
| QA_assistant, QA_report_assistant | QA Assistant | gpt-5-2-2025-12-11 |
| Deploy_assistant | Deploy Assistant | gpt-5-2-2025-12-11 |
| Doc_assistant | Documentation Assistant | claude-sonnet-5-5 |

## Flow and human gates

Each step with `interrupt_before: true` pauses until a human reviews the previous output and continues the run.

| # | Workflow node | Demo step | Human gate before node | Output |
|---|---|---|---|---|
| 1 | Ba_assistant | Gaps and enhancements | No (first step) | Gap analysis, Jira epic EPMCDMETST-82425 |
| 2 | Requirement_assistant | Requirements | Yes | Stories EPMCDMETST-82436, 82437, 82438 and sub-tasks |
| 3 | Plan_assistant | Plan and PR | Yes | Implementation plan, PR #1 |
| 4 | Design_assistant | Design | Yes | Confluence: Architecture, High Level Design, Low Level Design, Wireframes |
| 5 | Dev_assistant | Development hand-off | Yes | Hand-off to a human using `codemie-claude`; code in PR #2 |
| 6 | Code_review_assistant | Code review | Yes | Review comments in git |
| 7 | QA_assistant | Test design | Yes | Gherkin scenarios and Playwright tests |
| 8 | Deploy_assistant | Deployment | Yes | Build and local deploy commands (`build.bat`, `deploy-local.ps1`) |
| 9 | QA_report_assistant | Test results | Yes | `reports/junit.xml`, `reports/test-report.html` |
| 10 | Doc_assistant | Documentation | No (no pause configured; the owner reviews the final output) | Confluence pages, README, CHANGELOG |

The Dev step is deliberately a hand-off: the workflow prompt tells the assistant not to write application code, and a human writes it with `codemie-claude`.

Review decisions are recorded in `docs/hitl-log.md`.
