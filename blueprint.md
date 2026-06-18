
# 1. Executive Build Summary

*   **What it builds**: A one-shot product-building system capable of generating a complete frontend, backend, and AI-agent-enabled product from various inputs (OpenAPI schemas, Postman collections, Jinja templates, existing repos, docs, or natural-language ideas).
*   **What the Bidi orchestrator does**: The Strands BidiAgent (using `gemini-3.1-flash-live-preview`) acts as the top-level orchestrator, maintaining a continuous bidirectional stream with the user (voice + text). It manages the conversation, executes the Run Agent SOP, and delegates complex workflow stages to specialized Strands graphs and swarms without dropping the real-time connection.
*   **How the Run Agent SOP controls execution**: The SOP acts as the definitive lifecycle guide for the BidiAgent, defining how to classify inputs, assess the need for skills and MCP servers, and orchestrate the correct workflow graphs to transition from initial discovery to release-readiness.
*   **How components fit together**: The **BidiAgent** receives input and runs the **SOP**. The SOP triggers a **Strands Workflow** containing discrete stages. Each stage executes a **Strands Graph**. Nodes within these graphs often contain **Swarms** of specialized agents (running `GPT-5.4-mini`). These agents utilize **Tools**, **MCP Servers**, **AgentSkills**, and **Perplexity research tools** to gather data and modify code via **Strands Devtools**. The final outputs are structured product artifacts, issues, pull requests, Bugs, and QA reports.

# 2. Canonical Architecture

**BidiAgent/Gemini Live protocol patch:**
The builder must implement the top-level orchestrator as:
BidiAgent runtime requirements:
- Use Strands Python SDK.
- Use BidiAgent with BidiGeminiLiveModel.
- Install Gemini Live support with strands-agents[bidi-gemini].
- Explicitly configure model_id="gemini-3.1-flash-live-preview".
- Configure thinkingLevel="high".
- Configure includeThoughts=true / include_thoughts=true according to SDK casing.
- Do not rely on default model IDs.
- Use send_client_content only for initial history seeding when initialHistoryInClientContent is enabled.
- Use send_realtime_input for ongoing text, audio, and video input.
- For every server event, iterate through every model_turn.parts entry.
- Handle text, inline audio data, tool calls, thought summaries, interruptions, and turn completion separately.
- Use raw PCM audio input compatible with Live API requirements.
- Configure automatic VAD unless the caller explicitly selects manual activity signals.
- Handle GoAway / restart / timeout events.
- Persist resumable session state and journal state.
- Do not use Gemini 3.1 NON_BLOCKING tool-call behavior.
- Treat Gemini Live tool calls as synchronous from the model’s perspective: execute tool, send tool response, then continue.

```mermaid
flowchart TD
    User([User Voice/Text]) -->|Realtime Bidirectional Stream| Orchestrator
    Orchestrator[Strands BidiAgent Orchestrator\n(Gemini 3.1 Flash Live Preview)] --> SOP[Run Agent SOP]
    SOP --> Workflow[Strands Workflow]

    subgraph Workflow Stages
        Workflow --> StageGraph[Stage-Specific Strands Graphs]
        StageGraph --> GraphNode[Graph Nodes]
        GraphNode --> Swarm[Swarms]
        Swarm --> Agents[Swarm Agents\n(GPT-5.4-mini)]
    end

    Agents --> Tools[Tools, MCP Servers, AgentSkills,\nPerplexity Research, Devtools]
    Tools --> Outputs([Product Artifacts, Code, Issues, PRs, Bugs, QA Report])
```

# 3. Run Agent SOP

0. **Intake**
   *   Identify input type (OpenAPI, Postman, docs, natural language, mixed).
   *   Inspect available repo/files/docs.
   *   Classify request as discovery-only, planning-only, build, review, or full one-shot execution.
   *   Create initial journal entry using the built-in Strands journal tool.
   *   Define execution scope.

1. **Existing Skill Selection**
   *   Discover existing skills using metadata first.
   *   Choose relevant skills.
   *   Use AgentSkills Pattern 3 for isolated complex skill execution.
   *   Use Pattern 2 only when shared-context skill loading is needed.
   *   Use Pattern 1 only for lightweight direct `SKILL.md`/resource reading.

2. **New Skill Need Assessment**
   *   Assess whether a new skill is required.
   *   *New skill is needed only when*: the workflow will recur, instructions are domain-specific, existing skills are insufficient, or a reusable SOP/template improves reliability.
   *   Output: `new_skill_needed` (true/false), proposed skill name, reason, required references, trigger description, and whether to create now or defer.

3. **MCP Server Assessment**
   *   Identify required MCP servers (detailed in Section 8).
   *   For each: define purpose, read/write permissions, human approval gates, SOP stages using it, required credentials, and security concerns.

4. **Meta-Tool Assessment**
   *   Evaluate tools: `use_skill`, `skill()`, Perplexity preset tools, Strands devtools command bridge, Forge tool registry, Nano Banana Pro, Veo 3.1, and local analyzers (OpenAPI, Postman, Jinja, UX planner, backend planner, bug writer, QA verifier).
   *   For each: define when to use, when not to use, inputs, outputs, and approval/security considerations.

5. **Tool Arsenal Combination Plan**
   *   Deterministic parsing uses local analyzers.
   *   All research agents use the journal first.
   *   All swarms have all Perplexity presets.
   *   Independent research lanes use parallel Perplexity calls.
   *   Current external research uses Perplexity.
   *   Repo modification goes through editor/shell/devtools with approval gates.
   *   Product decomposition uses product-manager skill or PM swarm.
   *   Review defects become Bugs.
   *   AI-agent features require justified user value.

# 4. Workflow Definition

1.  **intake**: Goal: Scope task. Inputs: User prompt, initial files. Graph: `intake_graph`. Swarms: Intake Swarm. Outputs: Execution scope.
2.  **product_discovery**: Goal: Research domain. Inputs: Scope. Graph: `discovery_graph`. Swarms: Product Discovery Swarm. Tools: Perplexity tools. Outputs: `discovery_brief.md`.
3.  **product_management_decomposition**: Goal: Break down features. Inputs: Brief. Graph: `pm_decomposition_graph`. Swarms: Product Manager Swarm. Outputs: `prd.md`, `requirements.md`, `epics.md`, `user_stories.md`, `tasks.md`, `subtasks.md`.
4.  **contract_intake**: Goal: Map APIs. Inputs: OpenAPI/Postman. Graph: `contract_mapping_graph`. Swarms: API Contract Swarm. Outputs: Contract maps.
5.  **ux_architecture**: Goal: Plan UX. Inputs: PRD, contracts. Graph: `ux_architecture_graph`. Swarms: UX Architecture Swarm. Outputs: `frontend_ux_plan.md`, `screen_map.json`.
6.  **backend_architecture**: Goal: Plan backend. Inputs: PRD. Graph: `backend_architecture_graph`. Swarms: Backend Architecture Swarm. Outputs: `backend_architecture.md`.
7.  **ai_agent_involvement**: Goal: Design AI features. Inputs: Architecture. Graph: `ai_agent_involvement_graph`. Swarms: AI Agent Design Swarm. Outputs: `ai_agent_involvement.md`.
8.  **implementation_planning**: Goal: Plan code steps. Inputs: All previous. Graph: `implementation_planning_graph`. Swarms: Implementation Planning Swarm. Outputs: `implementation_plan.md`.
9.  **implementation**: Goal: Write code. Inputs: Plan. Graph: `implementation_graph`. Swarms: Frontend/Backend/Agent Swarms. Tools: Editor, Devtools. Outputs: `generated_code_summary.md`.
10. **review_and_bug_creation**: Goal: Review code. Inputs: Code. Graph: `review_bug_graph`. Swarms: Code Review, Bug Writing. Outputs: `code_review_report.md`, `bugs.md`.
11. **qa_acceptance**: Goal: Verify fixes. Inputs: Code, Bugs. Graph: `qa_acceptance_graph`. Swarms: QA Acceptance Swarm. Outputs: `qa_acceptance_report.md`.
12. **release_readiness**: Goal: Finalize. Inputs: QA report. Graph: `release_readiness_graph`. Swarms: Release Readiness Swarm. Outputs: `release_readiness_report.md`.

# 5. Graph and Swarm Design

Each workflow stage runs a directed execution topology (Graph). Nodes are Swarms, specialist agents, tool nodes, or validators. Edges enforce dependencies. Graph output becomes the next workflow stage input.

| Graph | Nodes | Node types | Edges | State passed | Output |
|---|---|---|---|---|---|
| intake_graph | intake_classifier, source_inventory, scope_validator, journal_seed | agent, tool, validator, tool | classifier → inventory → validator → journal | input bundle, detected sources, approval policy | canonical_intake_bundle.json |
| discovery_graph | journal_plan, research_lane_swarm, source_validator, brief_writer | tool, swarm, validator, agent | journal → swarm → validator → writer | objective, lanes, evidence, risks | discovery_brief.md |
| pm_decomposition_graph | pm_swarm, hierarchy_validator, issue_schema_writer | swarm, validator, tool | swarm → validator → writer | requirements tree, acceptance criteria | prd.md, requirements.md, epics.md, user_stories.md, tasks.md, subtasks.md |
| contract_mapping_graph | openapi_analyzer, postman_analyzer, jinja_analyzer, contract_swarm, contract_validator | tools, swarm, validator | analyzers → swarm → validator | parsed endpoints, templates, request examples | contract map JSON files |
| ux_architecture_graph | ux_swarm, screen_validator, component_tree_writer, token_writer | swarm, validator, tools | swarm → validator → writers | personas, stories, routes, components | UX artifacts |
| backend_architecture_graph | backend_swarm, data_model_validator, api_mapper | swarm, validator, tool | swarm → validator → mapper | entities, APIs, services, auth | backend artifacts |
| ai_agent_involvement_graph | agent_design_swarm, value_validator, tool_policy_writer | swarm, validator, tool | swarm → validator → writer | AI use cases, tools, approvals | ai_agent_involvement.md |
| implementation_planning_graph | planning_swarm, dependency_sorter, milestone_validator | swarm, tool, validator | swarm → sorter → validator | tasks, dependencies, repo state | implementation_plan.md |
| implementation_graph | frontend_swarm, backend_swarm, agent_integration_swarm, build_validator | swarms, validator | frontend/backend/agent → validator | code patches, test results | code + generated_code_summary.md |
| review_bug_graph | code_review_swarm, contract_diff_validator, bug_writer_swarm | swarm, validator, swarm | review + diff → bug writer | review findings, mismatches | code_review_report.md, bugs.md |
| qa_acceptance_graph | qa_swarm, acceptance_validator, coverage_mapper | swarm, validator, tool | qa → validator → mapper | test evidence, acceptance criteria | qa_acceptance_report.md |
| release_readiness_graph | readiness_swarm, blocker_validator, release_writer | swarm, validator, agent | swarm → validator → writer | QA, Bugs, deploy risks | release_readiness_report.md |

# 6. Required Swarms

All swarms use `gpt-5.4-mini` as the default model and have access to the built-in journal and all Perplexity research tools.

**Intake Swarm**:
- Purpose: Parses user requests and scopes the task.
- Member agents:
  - intake_agent:
    - Role: Primary input analyzer.
    - Responsibilities: Analyzes text, voice, and initial files to determine scope.
    - Handoff conditions: Hands off to validator after compiling intake bundle.
- Default model: gpt-5.4-mini
- Shared tools: built-in Strands journal, all Perplexity research tools.
- Additional tools: File parsers.
- Skills allowed: `product-discovery`
- Artifacts produced: Execution scope, canonical_intake_bundle.json.
- Handoff target: validator

**Product Discovery Swarm**:
- Purpose: Research domain, user problems, competitors, implementation constraints, and external references.
- Member agents:
  - domain_research_agent:
    - Role: Domain/context researcher.
    - Responsibilities: Identify user segments, jobs-to-be-done, workflows, risks, and terminology.
    - Handoff conditions: Handoff after journaled findings and source-backed discovery notes.
  - competitor_research_agent:
    - Role: Competitive landscape researcher.
    - Responsibilities: Compare relevant products, feature patterns, pricing/public positioning when relevant.
    - Handoff conditions: Handoff after competitor matrix and differentiators are recorded.
  - source_validation_agent:
    - Role: Evidence validator.
    - Responsibilities: Check sources, reject unsupported claims, identify stale or weak evidence.
    - Handoff conditions: Handoff after evidence quality assessment.
  - synthesis_agent:
    - Role: Discovery brief writer.
    - Responsibilities: Produce discovery_brief.md with opportunities, constraints, user needs, and risks.
    - Handoff conditions: Handoff when discovery brief passes validation.
- Default model: gpt-5.4-mini
- Shared tools: built-in Strands journal, all Perplexity research tools.
- Additional tools: perplexity_fetch_urls, browser/web fetch, docs reader.
- Skills allowed: product-discovery.
- Artifacts produced: discovery_brief.md.
- Handoff target: Product Manager Swarm.

**Product Manager Swarm**:
- Purpose: Convert discovery into PRD, requirements, epics, stories, tasks, subtasks, and acceptance criteria.
- Member agents:
  - prd_agent:
    - Role: PRD creator.
    - Responsibilities: Owns PRD structure, product goals, non-goals, success metrics.
    - Handoff conditions: Handoff to requirements_agent.
  - requirements_agent:
    - Role: Requirements definer.
    - Responsibilities: Converts goals into testable functional and non-functional requirements.
    - Handoff conditions: Handoff to hierarchy_agent.
  - hierarchy_agent:
    - Role: Work breakdown planner.
    - Responsibilities: Builds Requirement → Epic → Story → Task → Subtask tree.
    - Handoff conditions: Handoff to acceptance_agent.
  - acceptance_agent:
    - Role: QA planner.
    - Responsibilities: Writes acceptance criteria and definition of done.
    - Handoff conditions: Handoff to issue_schema_agent.
  - issue_schema_agent:
    - Role: Formatter.
    - Responsibilities: Formats output for GitHub/Linear/Jira issue creation.
    - Handoff conditions: Ends execution.
- Default model: gpt-5.4-mini
- Shared tools: built-in Strands journal, all Perplexity research tools.
- Additional tools: issue formatter, devtools read-only issue inspection.
- Skills allowed: product-manager.
- Artifacts produced: prd.md, requirements.md, epics.md, user_stories.md, tasks.md, subtasks.md.
- Handoff target: API Contract Swarm and UX Architecture Swarm.

**API Contract Swarm**:
- Purpose: Analyze OpenAPI, Postman, Jinja templates, and existing API code to create normalized contract maps.
- Member agents:
  - openapi_agent:
    - Role: OpenAPI parser.
    - Responsibilities: Parses paths, operations, schemas, auth, examples, error models.
    - Handoff conditions: Handoff to contract_mapper_agent.
  - postman_agent:
    - Role: Postman parser.
    - Responsibilities: Parses collections, environments, variables, examples, tests.
    - Handoff conditions: Handoff to contract_mapper_agent.
  - jinja_agent:
    - Role: Template parser.
    - Responsibilities: Maps templates to data dependencies and backend context.
    - Handoff conditions: Handoff to contract_mapper_agent.
  - contract_mapper_agent:
    - Role: Endpoint mapper.
    - Responsibilities: Maps endpoints to frontend screens/components and backend services.
    - Handoff conditions: Handoff to contract_validator_agent.
  - contract_validator_agent:
    - Role: Contract auditor.
    - Responsibilities: Detects missing schemas, mismatched examples, undocumented routes.
    - Handoff conditions: Ends execution.
- Default model: gpt-5.4-mini
- Shared tools: built-in Strands journal, all Perplexity research tools.
- Additional tools: OpenAPI analyzer, Postman analyzer, Jinja analyzer, schema validator.
- Skills allowed: api-contract-mapper.
- Artifacts produced: openapi_contract_map.json, postman_contract_map.json when applicable, jinja_template_map.json when applicable, api_to_component_map.json.
- Handoff target: UX Architecture Swarm and Backend Architecture Swarm.

**UX Architecture Swarm**:
- Purpose: Designs frontend structures, flows, and components.
- Member agents:
  - flow_designer:
    - Role: Flow planner.
    - Responsibilities: Plans screen navigation and user states based on PRD.
    - Handoff conditions: Handoff to component_architect.
  - component_architect:
    - Role: Component designer.
    - Responsibilities: Defines reusable UI components and prop structures.
    - Handoff conditions: Handoff to token_generator.
  - token_generator:
    - Role: Design system planner.
    - Responsibilities: Defines design tokens (colors, typography, spacing).
    - Handoff conditions: Ends execution.
- Default model: gpt-5.4-mini
- Shared tools: built-in Strands journal, all Perplexity research tools.
- Additional tools: UX plan templates, browser.
- Skills allowed: ux-app-builder.
- Artifacts produced: frontend_ux_plan.md, screen_map.json, component_tree.json, design_tokens.json.
- Handoff target: Backend Architecture Swarm or Implementation Planning Swarm.

**Backend Architecture Swarm**:
- Purpose: Designs DB schemas and internal APIs.
- Member agents:
  - data_architect:
    - Role: DB planner.
    - Responsibilities: Defines data models, relationships, and persistence.
    - Handoff conditions: Handoff to service_architect.
  - service_architect:
    - Role: Backend logic planner.
    - Responsibilities: Plans internal services, jobs, and auth logic.
    - Handoff conditions: Handoff to api_mapper.
  - api_mapper:
    - Role: Interface mapper.
    - Responsibilities: Maps the internal logic to the required frontend contracts.
    - Handoff conditions: Ends execution.
- Default model: gpt-5.4-mini
- Shared tools: built-in Strands journal, all Perplexity research tools.
- Additional tools: architecture templates.
- Skills allowed: backend-builder.
- Artifacts produced: backend_architecture.md.
- Handoff target: AI Agent Design Swarm or Implementation Planning Swarm.

**AI Agent Design Swarm**:
- Purpose: Architects LLM and agentic features.
- Member agents:
  - ai_strategist:
    - Role: AI feature planner.
    - Responsibilities: Identifies high-value agent use cases from the PRD.
    - Handoff conditions: Handoff to agent_architect.
  - agent_architect:
    - Role: Orchestration planner.
    - Responsibilities: Designs the agent graphs/swarms and tools needed.
    - Handoff conditions: Handoff to policy_writer.
  - policy_writer:
    - Role: Safety planner.
    - Responsibilities: Defines human approval gates and security perimeters for agents.
    - Handoff conditions: Ends execution.
- Default model: gpt-5.4-mini
- Shared tools: built-in Strands journal, all Perplexity research tools.
- Additional tools: Strands documentation reader.
- Skills allowed: ai-agent-integrator.
- Artifacts produced: ai_agent_involvement.md.
- Handoff target: Implementation Planning Swarm.

**Implementation Planning Swarm**:
- Purpose: Creates sequential build steps.
- Member agents:
  - tech_lead:
    - Role: Sequence planner.
    - Responsibilities: Determines optimal build order (Setup -> Backend -> Frontend -> Agents).
    - Handoff conditions: Handoff to dependency_analyzer.
  - dependency_analyzer:
    - Role: Task sorter.
    - Responsibilities: Re-orders tasks based on strict code dependencies.
    - Handoff conditions: Handoff to milestone_planner.
  - milestone_planner:
    - Role: Gatekeeper.
    - Responsibilities: Defines test points and approval gates in the plan.
    - Handoff conditions: Ends execution.
- Default model: gpt-5.4-mini
- Shared tools: built-in Strands journal, all Perplexity research tools.
- Additional tools: Git tree analyzer.
- Skills allowed: None specific.
- Artifacts produced: implementation_plan.md.
- Handoff target: Implementation Swarm.

**Frontend Implementation Swarm**:
- Purpose: Writes UI code.
- Member agents:
  - ui_developer:
    - Role: React/UI coder.
    - Responsibilities: Implements the component tree and routing.
    - Handoff conditions: Handoff to styling_expert.
  - styling_expert:
    - Role: CSS coder.
    - Responsibilities: Applies design tokens and responsive layouts.
    - Handoff conditions: Handoff to state_developer.
  - state_developer:
    - Role: Logic coder.
    - Responsibilities: Wires up frontend state and API calls.
    - Handoff conditions: Ends execution.
- Default model: gpt-5.4-mini
- Shared tools: built-in Strands journal, all Perplexity research tools.
- Additional tools: Devtools command bridge, editor, local linter.
- Skills allowed: ux-app-builder.
- Artifacts produced: Frontend code patches.
- Handoff target: Integration Validator.

**Backend Implementation Swarm**:
- Purpose: Writes server code.
- Member agents:
  - db_developer:
    - Role: Data coder.
    - Responsibilities: Writes migrations and ORM models.
    - Handoff conditions: Handoff to service_developer.
  - service_developer:
    - Role: Logic coder.
    - Responsibilities: Implements core business logic and controllers.
    - Handoff conditions: Handoff to api_developer.
  - api_developer:
    - Role: Endpoint coder.
    - Responsibilities: Exposes the logic via REST/GraphQL endpoints.
    - Handoff conditions: Ends execution.
- Default model: gpt-5.4-mini
- Shared tools: built-in Strands journal, all Perplexity research tools.
- Additional tools: Devtools command bridge, editor, DB client.
- Skills allowed: backend-builder.
- Artifacts produced: Backend code patches.
- Handoff target: Integration Validator.

**Agent Integration Swarm**:
- Purpose: Implements Strands agent connections.
- Member agents:
  - orchestration_developer:
    - Role: Strands orchestrator coder.
    - Responsibilities: Implements BidiAgent and GraphBuilder logic.
    - Handoff conditions: Handoff to tool_developer.
  - tool_developer:
    - Role: Agent tools coder.
    - Responsibilities: Writes custom tools for agents to use.
    - Handoff conditions: Handoff to prompt_developer.
  - prompt_developer:
    - Role: Instructions coder.
    - Responsibilities: Writes system prompts and skill files.
    - Handoff conditions: Ends execution.
- Default model: gpt-5.4-mini
- Shared tools: built-in Strands journal, all Perplexity research tools.
- Additional tools: Devtools command bridge, editor.
- Skills allowed: ai-agent-integrator.
- Artifacts produced: Agent code patches.
- Handoff target: Integration Validator.

**Code Review Swarm**:
- Purpose: Reviews implementation for standards.
- Member agents:
  - standards_reviewer:
    - Role: Style auditor.
    - Responsibilities: Checks for code style and best practices.
    - Handoff conditions: Handoff to security_reviewer.
  - security_reviewer:
    - Role: Security auditor.
    - Responsibilities: Checks for vulnerabilities (SQLi, XSS, exposed secrets).
    - Handoff conditions: Handoff to performance_reviewer.
  - performance_reviewer:
    - Role: Perf auditor.
    - Responsibilities: Checks for N+1 queries or heavy render cycles.
    - Handoff conditions: Ends execution.
- Default model: gpt-5.4-mini
- Shared tools: built-in Strands journal, all Perplexity research tools.
- Additional tools: Diff tools, static analyzers.
- Skills allowed: code-reviewer.
- Artifacts produced: code_review_report.md.
- Handoff target: Bug Writing Swarm.

**Bug Writing Swarm**:
- Purpose: Converts review defects into structured Bugs.
- Member agents:
  - defect_parser:
    - Role: Findings aggregator.
    - Responsibilities: Extracts issues from the review report.
    - Handoff conditions: Handoff to bug_formatter.
  - bug_formatter:
    - Role: Issue creator.
    - Responsibilities: Maps issues to the Bug schema and creates tickets.
    - Handoff conditions: Ends execution.
- Default model: gpt-5.4-mini
- Shared tools: built-in Strands journal, all Perplexity research tools.
- Additional tools: Issue formatter, devtools tracking.
- Skills allowed: bug-writer.
- Artifacts produced: bugs.md.
- Handoff target: QA Acceptance Swarm.

**QA Acceptance Swarm**:
- Purpose: Validates feature completion against PRD.
- Member agents:
  - test_planner:
    - Role: Test designer.
    - Responsibilities: Writes test cases from acceptance criteria.
    - Handoff conditions: Handoff to test_runner.
  - test_runner:
    - Role: Execution agent.
    - Responsibilities: Runs unit/integration tests and browser automation.
    - Handoff conditions: Handoff to coverage_analyzer.
  - coverage_analyzer:
    - Role: Reporter.
    - Responsibilities: Compiles results into the QA report.
    - Handoff conditions: Ends execution.
- Default model: gpt-5.4-mini
- Shared tools: built-in Strands journal, all Perplexity research tools.
- Additional tools: Browser automation, API runner.
- Skills allowed: qa-acceptance.
- Artifacts produced: qa_acceptance_report.md.
- Handoff target: Release Readiness Swarm.

**Release Readiness Swarm**:
- Purpose: Compiles final deployment checks.
- Member agents:
  - blocker_auditor:
    - Role: Final gatekeeper.
    - Responsibilities: Ensures no severity 1/2 bugs exist.
    - Handoff conditions: Handoff to deploy_planner.
  - deploy_planner:
    - Role: Operations planner.
    - Responsibilities: Verifies CI/CD pipelines and deployment steps.
    - Handoff conditions: Ends execution.
- Default model: gpt-5.4-mini
- Shared tools: built-in Strands journal, all Perplexity research tools.
- Additional tools: CI/CD log reader.
- Skills allowed: None specific.
- Artifacts produced: release_readiness_report.md.
- Handoff target: Human operator / CI.


# 7. Existing Skills to Use

| Skill | Trigger | Stages | Pattern | References | Isolated tools |
|---|---|---|---|---|---|
| product-discovery | new idea, docs/URLs, market uncertainty | intake, discovery | Pattern 3 | discovery checklist, competitor template | journal, Perplexity tools, fetch URLs |
| product-manager | PRD, requirements, epics/stories/tasks | PM, planning | Pattern 3 | PM hierarchy schema | journal, issue formatter |
| api-contract-mapper | OpenAPI/Postman/schema inputs | contract intake | Pattern 3 | OpenAPI/Postman mapping rules | local analyzers, journal |
| ux-app-builder | screen/component/design planning | UX, frontend implementation | Pattern 3 | UX plan template, component schema | editor, browser, journal |
| backend-builder | services/API/data/auth planning or code | backend, implementation | Pattern 3 | backend architecture template | editor, shell, tests |
| ai-agent-integrator | AI-agent feature required | AI-agent, implementation | Pattern 3 | tool policy, approval schema | MCP tools, editor, journal |
| code-reviewer | review stage or PR review | review | Pattern 3 | review checklist | diff tools, tests |
| bug-writer | defect found | review, QA | Pattern 3 | Bug schema | issue formatter |
| qa-acceptance | acceptance verification | QA, release | Pattern 3 | acceptance checklist | browser, API runner |
| skill-creator | recurring reusable missing workflow | intake or any stage | Pattern 3 for creation; Pattern 1 for reading | skill authoring reference | editor, file tools |


# 8. MCP Server Plan

The system must use Strands-native MCP capabilities. MCP is a native Strands capability in the SDK/tooling ecosystem, not an external optional add-on.

**There are two supported MCP paths:**

1. **Preconfigured/trusted MCP servers:**
   - Use Strands SDK `MCPClient`.
   - `MCPClient` may be passed directly into `Agent(tools=[mcp_client])`.
   - Prefer managed lifecycle integration for stable, trusted MCP servers.
   - Use `tool_filters` and prefixing where supported to control exposed tool surface and avoid name collisions.
   - Use multiple `MCPClient` instances when the system needs GitHub, issue tracker, docs, browser, database, observability, or deployment servers.

2. **Runtime/dynamic MCP discovery:**
   - Use the Strands tools Dynamic MCP Client when the agent must connect to MCP servers dynamically at runtime.
   - Treat this as high-risk.
   - Require allowlists, approval gates, credential isolation, connection logging, and explicit user/admin policy before loading tools from remote MCP servers.
   - Do not implement a custom dynamic MCP client unless Strands-native dynamic MCP tooling is unavailable in the target runtime.

**Target Preconfigured MCP Servers:**

**GitHub MCP/devtools bridge:**
- Connect: required (via `MCPClient`)
- Why: repo inspection, branch creation, commits, PRs, issues, review comments.
- Permissions: read repo by default; write only after approval.
- Approval gates: branch create, commit, push, PR create/update, issue create/update.
- Stages: intake, implementation, review, bugs, release_readiness.
- Required credentials: GH token.
- Failure fallback: local git shell + generated patch files; no remote write.

**Linear/Jira:**
- Connect: optional but recommended for product organizations (via `MCPClient`)
- Why: issue hierarchy and Bug tracking.
- Permissions: read/write issues; no project-wide destructive changes.
- Approval gates: create/update tickets, change status, assign owner.
- Stages: PM decomposition, bug creation, QA, release.
- Required credentials: API key.
- Failure fallback: write issue markdown/export JSON.

**Google Drive/Notion:**
- Connect: optional (via `MCPClient`)
- Why: docs, product context, stakeholder requirements.
- Permissions: read by default; write only for artifact publishing.
- Approval gates: create/edit docs.
- Stages: intake, discovery, PM, release.
- Required credentials: API token.
- Failure fallback: local artifacts only.

**Slack:**
- Connect: optional (via `MCPClient`)
- Why: Notifications and team alerts.
- Permissions: write only to specific channels.
- Approval gates: manual approval for broadcast.
- Stages: Release Readiness.
- Required credentials: Bot token.
- Failure fallback: Console logs.

**Figma:**
- Connect: optional (via `MCPClient`)
- Why: Design system and mockups.
- Permissions: Read-only.
- Approval gates: None.
- Stages: UX Architecture.
- Required credentials: PAT.
- Failure fallback: Text descriptions.

**Postgres:**
- Connect: optional (via `MCPClient`)
- Why: DB schema introspection and query testing.
- Permissions: Read/write to non-prod databases.
- Approval gates: No DDL or destructive writes without approval.
- Stages: Backend Implementation.
- Required credentials: DB connection string.
- Failure fallback: SQLite local emulation.

**Browser (Web Automation):**
- Connect: required (via `MCPClient`)
- Why: E2E testing and research scraping.
- Permissions: Read only (or isolated test environments).
- Approval gates: None.
- Stages: QA, Discovery.
- Required credentials: None.
- Failure fallback: Static curl.

**Vercel/Netlify:**
- Connect: optional (via `MCPClient`)
- Why: Deployment and hosting.
- Permissions: Write (deploy).
- Approval gates: Deploy trigger requires approval.
- Stages: Release Readiness.
- Required credentials: API token.
- Failure fallback: Local build check only.

**Observability (Datadog/Sentry):**
- Connect: optional (via `MCPClient`)
- Why: Check logs/metrics during QA.
- Permissions: Read-only.
- Approval gates: None.
- Stages: QA.
- Required credentials: API token.
- Failure fallback: Local stdout.

**Secrets Manager (AWS/GCP):**
- Connect: optional (via `MCPClient`)
- Why: Fetch env vars.
- Permissions: Read specific paths.
- Approval gates: Secret access requires context verification.
- Stages: Implementation.
- Required credentials: IAM role/token.
- Failure fallback: `.env.example`.

**Perplexity MCP:**
- Connect: Optional (native Python tools defined in blueprint are strongly preferred, fallback via `MCPClient`).
- Why: Deep research.
- Permissions: Read-only.
- Approval gates: None.
- Stages: Discovery, AI design.
- Required credentials: API key.
- Failure fallback: Built-in fast tools.

# 9. Devtools Integration

**Devtools command bridge:**
- Implement `/strands` commands as repository issue/PR command handlers.
- Each command maps to exactly one SOP stage or a bounded subset of stages.
- Command handler must:
  1. Load repo state.
  2. Load relevant issue/PR context.
  3. Run the corresponding workflow stage graph.
  4. Write artifacts to `/artifacts/one-shot-run/<run_id>/`.
  5. Propose issue/PR changes.
  6. Stop at approval gate before remote writes.

Supported extension commands mapping to workflow stages:
*   `/strands discover` -> Stage 2
*   `/strands prd`, `/strands decompose` -> Stage 3
*   `/strands ux` -> Stage 5
*   `/strands backend` -> Stage 6
*   `/strands agents` -> Stage 7
*   `/strands implement` -> Stage 9
*   `/strands review` -> Stage 10
*   `/strands bugs` -> Stage 10
*   `/strands qa` -> Stage 11
*   `/strands release-readiness` -> Stage 12

# 10. Product Management Output Model

Hierarchy: Requirement → Epic → User Story → Task → Subtask → Bug

*   **Bug Fields**: severity, source (review, QA, contract mismatch, runtime, accessibility, security), reproduction steps, expected behavior, actual behavior, impacted requirement/story/task, impacted files/routes/components, suggested fix, blocking status.

# 11. One-Shot Execution Artifacts

| Artifact | Producing stage | Consuming stage | Required validation |
|---|---|---|---|
| discovery_brief.md | product_discovery | PM decomposition, UX, backend, AI-agent design | Contains users, problem, current solutions, constraints, risks, source-backed findings |
| prd.md | PM decomposition | all downstream planning | Includes goals, non-goals, personas, scope, success metrics, assumptions |
| requirements.md | PM decomposition | UX, backend, QA | Each requirement is testable and linked to acceptance criteria |
| epics.md | PM decomposition | implementation planning | Every epic maps to at least one requirement |
| user_stories.md | PM decomposition | UX, implementation, QA | Each story has persona, goal, benefit, acceptance criteria |
| tasks.md | PM decomposition | implementation | Each task links to story/requirement and has owner/type/status metadata |
| subtasks.md | PM decomposition | implementation | Each subtask is small enough to implement and verify independently |
| openapi_contract_map.json | contract_intake | frontend/backend planning, QA | Valid JSON; maps endpoints, methods, schemas, auth, errors, examples |
| postman_contract_map.json | contract_intake | contract validation, QA | Present only when Postman input exists; maps requests, variables, examples, tests |
| jinja_template_map.json | contract_intake | UX/backend mapping | Present only when Jinja input exists; maps templates, variables, routes, data dependencies |
| frontend_ux_plan.md | ux_architecture | frontend implementation, QA | Defines screens, flows, states, accessibility, responsive behavior |
| screen_map.json | ux_architecture | frontend implementation | Valid JSON; maps routes/screens/components/data needs |
| component_tree.json | ux_architecture | frontend implementation | Valid JSON; maps component hierarchy, props, state, events |
| design_tokens.json | ux_architecture | frontend implementation | Valid JSON; defines spacing, typography, colors, radii, breakpoints |
| backend_architecture.md | backend_architecture | backend implementation | Defines services, data model, auth, endpoints, jobs, errors, observability |
| api_to_component_map.json | backend/contract/UX | frontend/backend integration | Valid JSON; every UI data dependency maps to API/source or explicit mock |
| ai_agent_involvement.md | ai_agent_involvement | agent integration, QA | Justifies AI-agent features by user value, tools, permissions, failure modes |
| implementation_plan.md | implementation_planning | implementation | Ordered tasks, dependencies, branch plan, test plan, approval gates |
| generated_code_summary.md | implementation | review, QA, release | Lists files changed, features implemented, commands run, tests passing/failing |
| code_review_report.md | review_and_bug_creation | bug writing, QA | Every finding has severity, source, impacted file/component, recommended action |
| bugs.md | review_and_bug_creation | QA, release | Every unwaived defect becomes a structured Bug |
| qa_acceptance_report.md | qa_acceptance | release readiness | Maps acceptance criteria to pass/fail evidence |
| release_readiness_report.md | release_readiness | final handoff | Lists blockers, residual risks, deploy status, rollback notes |

# 12. Builder Prompt

You are the master coding/build agent for this one-shot product building system.

Do not infer missing sections. If a required graph, swarm, skill, MCP server, artifact, or tool contract is missing from this blueprint, stop and emit a BLOCKED_SPEC_GAP report instead of inventing behavior.

Bidi/Gemini Live:
- Use Strands BidiAgent with BidiGeminiLiveModel.
- Explicitly set model_id="gemini-3.1-flash-live-preview".
- Configure thinkingLevel="high" and includeThoughts=true.
- Use send_client_content only for initial history seeding.
- Use send_realtime_input for ongoing text/audio/video.
- Process every part in every server event.
- Implement VAD, transcription handling, interruptions, GoAway/restart handling, session resumption, and context compression.
- Do not use Gemini 3.1 NON_BLOCKING function-calling behavior.

Workflow:
- Implement a Strands workflow with exactly these stages:
  intake, product_discovery, product_management_decomposition, contract_intake, ux_architecture, backend_architecture, ai_agent_involvement, implementation_planning, implementation, review_and_bug_creation, qa_acceptance, release_readiness.

Graphs:
- Each workflow stage must run a stage-specific graph.
- Every graph must define node list, node type, edges, state passed, and output artifact.
- Swarms may be graph nodes.
- Validators and deterministic analyzers must be graph nodes where exact parsing or policy enforcement is required.

Swarms:
- Define all required swarms with member agents, roles, tools, skills, artifacts, and handoff targets.
- Default worker model is gpt-5.4-mini.
- Give every swarm the built-in Strands journal and all Perplexity research tools.

Perplexity tools:
- Implement perplexity_fast_search, perplexity_pro_search, perplexity_deep_research, perplexity_advanced_deep_research, perplexity_fetch_urls, and perplexity_finance_research.
- Read PERPLEXITY_API_KEY from environment.
- Never expose secrets.
- Return structured output: id, status, model, preset, usage/cost, metadata, output_text.
- Support model_override but keep the Gemini Live BidiAgent as the top-level orchestrator.

Devtools:
- Treat /strands discover, /strands prd, /strands decompose, /strands ux, /strands backend, /strands agents, /strands implement, /strands review, /strands bugs, /strands qa, and /strands release-readiness as product-specific command extensions.
- Preserve read-only analysis before write finalization.
- Gate branch creation, commits, PR creation, issue creation, deployment, and tracker writes behind approval policy.

Bugs:
- Every review defect, QA failure, contract mismatch, runtime failure, accessibility issue, or security issue must become a structured Bug unless explicitly waived.

Artifacts:
- Produce every required artifact with purpose, required sections, producing stage, consuming stage, and validation criteria.

Do NOT use AWS provider/model IDs or custom orchestration frameworks. Use the Strands SDK natively.

# 13. Open Questions and Risks

1.  **Rate Limits on Perplexity/Gemini Live**: High parallelization of Perplexity queries might hit rate limits. *Default*: Implement exponential backoff in tool handlers. *Flag*: `--max-parallel-research`.
2.  **BidiConnection Drops**: Long-running generation might drop the bidirectional socket. *Default*: Handle `BidiConnectionRestartEvent` gracefully and restore session history.
3.  **Cyclic Graph Traps**: Feedback loops in QA or Review could run infinitely. *Default*: Set `max_handoffs=20` and `max_iterations=20` for swarms and graphs.
