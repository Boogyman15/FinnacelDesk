# FinnacleDesk --- System Architecture

> **AI-powered employee service desk** combining retrieval-augmented
> generation (RAG), deterministic business rules, and human approval
> workflows to answer finance-policy questions and process expense
> claims.

## 1. System at a Glance

FinnacleDesk is organized into four logical areas:

1.  **Presentation** --- employee chat, receipt upload, and manager
    approval dashboard.
2.  **Application and intelligence** --- FastAPI request handling,
    LangGraph orchestration, MCP tools, receipt processing, and
    deterministic claim decisions.
3.  **Data** --- policy knowledge base, claims database, and CSV
    configuration.
4.  **External services** --- Google Gemini for language, vision, and
    embeddings; LangSmith for optional tracing.

``` mermaid
flowchart TB
    U[Employee / Manager] --> UI[Web UI<br/>Chat · Receipt Upload · Approval Dashboard]
    UI -->|HTTPS POST /api/chat| API[FastAPI<br/>main.py]

    API --> H[Message Handler<br/>handler.py]
    H --> G[Pre-AI Guardrails<br/>guard.py]
    G -->|Policy question| AG[LangGraph Agent<br/>agent.py]
    G -->|Receipt image| RF[Receipt Flow<br/>receipt_flow.py]
    G -->|Claim confirmation| CD[Claim Decision<br/>claim_decision.py]

    AG <--> MR[MCP Runtime<br/>mcp_runtime.py]
    MR <--> MCP[MCP Server<br/>finnacle_mcp_server/server.py]
    MCP --> HS[search_handbook()]
    MCP --> GC[get_my_claims()]

    HS --> RAG[Handbook Search<br/>handbook_search.py]
    RAG --> CH[(ChromaDB<br/>Policy Embeddings)]
    GC --> DB[(SQLite<br/>claims.db)]

    RF --> RR[Receipt Reader<br/>receipt_reader.py]
    RR --> GEM[Google Gemini<br/>Text · Vision · Embeddings]
    RR --> DB

    CD --> RULES[Claim Rules<br/>claim_rules.py]
    CD --> APPROVALS[Approvals<br/>approvals.py]
    RULES --> CFG[Rule Card CSV<br/>rule_card.csv]
    APPROVALS --> DB
    APPROVALS --> MGR[Manager Review]
    MGR -->|Signed decision| APPROVALS

    H --> RESP[Response + Citations]
    RESP --> UI

    GEM -. optional tracing .-> LS[LangSmith]
```

## 2. Architecture Layers

### 2.1 Presentation Layer

The browser-based client is the entry point for employees and managers.

  -----------------------------------------------------------------------
  Component                           Responsibility
  ----------------------------------- -----------------------------------
  Chat UI                             Ask finance-policy questions and
                                      view answers with citations

  Receipt upload                      Submit receipt images for
                                      extraction and claim creation

  Manager dashboard                   Review claims requiring manual
                                      approval
  -----------------------------------------------------------------------

Requests are sent to the backend over HTTPS. The employee identity must
be derived from the authenticated session rather than trusted from
message text.

### 2.2 Application Layer

  ---------------------------------------------------------------------------------
  Component               File                              Responsibility
  ----------------------- --------------------------------- -----------------------
  FastAPI server          `main.py`                         HTTP routes such as
                                                            `/api/chat`,
                                                            `/api/employees`, and
                                                            `/approval/{token}`

  Message handler         `handler.py`                      Validates employee
                                                            context, routes
                                                            requests, applies
                                                            guardrails, and
                                                            enriches responses with
                                                            citations

  Guardrails              `guard.py`                        Rejects unauthorized or
                                                            suspicious requests
                                                            before AI processing

  LangGraph agent         `agent.py`                        Runs the model/tool
                                                            state machine, with a
                                                            maximum of four AI
                                                            calls

  MCP runtime             `mcp_runtime.py`                  Manages the MCP server
                                                            subprocess lifecycle

  MCP server              `finnacle_mcp_server/server.py`   Exposes approved tools
                                                            to the agent
  ---------------------------------------------------------------------------------

**MCP tools**

-   `search_handbook(question)` --- retrieves relevant finance-policy
    passages.
-   `get_my_claims(employee_id)` --- returns claims authorized for the
    requesting employee.

### 2.3 AI Agent Layer

The LangGraph agent coordinates Gemini model calls and MCP tool
execution. The model decides whether a tool is needed; tools perform
bounded operations; the model then produces a user-facing response using
the returned context.

``` mermaid
flowchart TD
    S([User message]) --> M[Model step]
    M --> Q{Tool call requested?}
    Q -->|No| E([Return response])
    Q -->|Yes| T[Execute MCP tools]
    T --> C{AI call limit reached?}
    C -->|Yes| E
    C -->|No| M
```

The configured execution limit is **four AI calls per agent run**. The
tool layer should remain narrowly scoped and enforce authorization
independently of model instructions.

### 2.4 Receipt Processing Layer

Receipt processing extracts information from an uploaded image and
stages a claim for employee confirmation.

  -----------------------------------------------------------------------
  Component               File                    Responsibility
  ----------------------- ----------------------- -----------------------
  Receipt flow            `receipt_flow.py`       Manages the
                                                  pending-claim workflow
                                                  and confirmation state

  Receipt reader          `receipt_reader.py`     Uses Gemini Vision to
                                                  extract fields,
                                                  validate the result,
                                                  and scan receipt text
                                                  for prompt-injection
                                                  attempts
  -----------------------------------------------------------------------

Typical extracted fields include vendor, amount, date, and expense
category. The extracted details are shown to the employee before the
claim is submitted for decisioning.

### 2.5 Decision Engine Layer

Claim outcomes are determined by deterministic application logic rather
than by free-form LLM judgment.

  -----------------------------------------------------------------------
  Component               File                    Responsibility
  ----------------------- ----------------------- -----------------------
  Claim decision          `claim_decision.py`     Loads decision
                                                  configuration, invokes
                                                  validators, and applies
                                                  auto-approval
                                                  guardrails

  Claim rules             `claim_rules.py`        Enforces meal limits,
                                                  submission deadlines,
                                                  and duplicate checks

  Approvals               `approvals.py`          Creates signed approval
                                                  links, verifies HMAC
                                                  signatures, and records
                                                  decisions idempotently
  -----------------------------------------------------------------------

Possible outcomes:

-   `approved` --- all required checks pass and auto-approval is
    permitted.
-   `refused` --- a defined policy rule rejects the claim.
-   `manager_review` --- the claim requires a manager decision.

``` mermaid
flowchart TD
    A[Employee confirms extracted receipt] --> B[Load rule card]
    B --> C[Validate business rules]
    C --> D[Apply auto-approval guardrails]
    D --> E[Scan receipt text for suspicious instructions]
    E --> F{Decision}
    F -->|Eligible| G[Approved]
    F -->|Policy violation| H[Refused]
    F -->|Exception / review required| I[Manager review]
    I --> J[Generate signed approval link]
    J --> K[Manager approves or rejects]
    K --> L[Verify signature and record decision]
```

## 3. Data Layer

  ------------------------------------------------------------------------------
  Store                   Location                       Contents / purpose
  ----------------------- ------------------------------ -----------------------
  ChromaDB                `chroma_data/`                 Vector embeddings and
                                                         policy chunks used for
                                                         semantic retrieval

  SQLite                  `data/claims.db`               Expense claims and
                                                         their workflow states

  Employee registry       `data/employees.csv`           Employee reference data

  Rule card               `data/rule_card.csv`           Configurable
                                                         decision-table inputs

  Seed claims             `data/expense_claims.csv`      Initial/sample claim
                                                         data

  Finance handbook        `handbook/finance-policy.md`   Source document indexed
                                                         for RAG
  ------------------------------------------------------------------------------

### 3.1 RAG Indexing and Retrieval

``` mermaid
flowchart TD
    P[handbook/finance-policy.md] --> SPLIT[Split policy into rule chunks]
    SPLIT --> META[Extract rule ID, title, and text]
    META --> EMB[Generate embeddings with Gemini]
    EMB --> VDB[(Persist chunks in ChromaDB)]

    Q[Employee question] --> QE[Embed query]
    QE --> SEARCH[Cosine-similarity search]
    VDB --> SEARCH
    SEARCH --> TOP[Return top 5 passages and scores]
    TOP --> LLM[Gemini generates grounded answer]
    LLM --> VALIDATE[Validate cited rule IDs]
    VALIDATE --> OUT[Answer with citations and confidence]
```

The indexer splits the handbook by policy rule, creates embeddings, and
stores the chunks in ChromaDB. At runtime, the query is embedded and
matched against the vector store. The top five passages are supplied to
the model as grounding context.

The handler validates that rule IDs cited in the generated answer are
present in the retrieved passages. Invented rule IDs are removed, and
confidence is derived from retrieval evidence (for example, the
documented `0.7` verification threshold).

### 3.2 Claim Data Lifecycle

``` mermaid
stateDiagram-v2
    [*] --> waiting: Receipt extracted and staged
    waiting --> approved: Rules pass / manager approves
    waiting --> refused: Rule fails / manager rejects
    waiting --> manager_review: Manual review required
    manager_review --> approved: Manager approves
    manager_review --> refused: Manager rejects
    approved --> [*]
    refused --> [*]
```

## 4. Security Architecture

Security is enforced at multiple independent boundaries. The LLM is not
an authorization boundary and must not be trusted to enforce access
control by itself.

``` mermaid
flowchart TD
    A[Incoming request] --> B[1. Input validation]
    B --> C[2. Pre-AI guardrails]
    C --> D[3. Tool authorization]
    D --> E[4. Post-retrieval validation]
    E --> F[5. Receipt text scanning]
    F --> G[6. Business rules and approval controls]
    G --> H[Response or recorded claim decision]
```

  -----------------------------------------------------------------------
  Layer                               Control
  ----------------------------------- -----------------------------------
  1\. Input validation                Employee identity from session;
                                      image type/size checks;
                                      field-length limits

  2\. Pre-AI guardrails               Blocks employee-ID injection and
                                      other prohibited requests before
                                      model invocation

  3\. Tool authorization              Restricts claim lookup to the
                                      authenticated employee; prevents
                                      cross-employee access

  4\. Post-retrieval validation       Checks cited rule IDs against
                                      retrieved passages and assigns
                                      evidence-based confidence

  5\. Receipt text scanning           Detects suspicious embedded
                                      instructions and routes
                                      questionable receipts to human
                                      review

  6\. Business rules                  Enforces claim policy,
                                      auto-approval conditions, signed
                                      manager decisions, and idempotent
                                      recording
  -----------------------------------------------------------------------

**Important security properties**

-   Identity and authorization come from trusted server-side context,
    not user-supplied prompt text.
-   Every data-access tool performs its own authorization checks.
-   Receipt contents are untrusted input; instructions printed on a
    receipt must never override application policy.
-   Manager approval links are cryptographically signed and decisions
    are recorded idempotently.
-   Suspicious or ambiguous claims should be escalated rather than
    automatically approved.

## 5. External Services

  -----------------------------------------------------------------------
  Service                             Usage
  ----------------------------------- -----------------------------------
  Google Gemini 2.0 Flash Lite        Text generation, receipt
                                      vision/OCR, and embedding
                                      generation through the Google GenAI
                                      SDK

  LangSmith (optional)                Agent tracing, monitoring, and cost
                                      visibility
  -----------------------------------------------------------------------

External API calls should be protected with timeouts, bounded retries,
and appropriate error handling. API keys must be provided through
environment variables or a secrets manager and must never be committed
to source control.

## 6. Technology Stack

  Area                        Technology
  --------------------------- ------------------------------
  Language                    Python 3.12+
  API                         FastAPI
  Agent orchestration         LangGraph
  LLM / vision / embeddings   Google Gemini 2.0 Flash Lite
  Vector store                ChromaDB 1.5.9
  Claims database             SQLite
  Tool protocol               MCP 1.30.0
  Validation                  Pydantic
  Retry handling              Tenacity
  File uploads                python-multipart
  Testing                     pytest
  Observability               LangSmith (optional)

## 7. Runtime and Performance Notes

-   The current deployment is designed around a lightweight application
    and SQLite-backed claim store.
-   SQLite is appropriate for a small deployment; PostgreSQL is a likely
    next step for higher write concurrency and production scale.
-   Gemini API latency is the primary variable-latency dependency.
-   ChromaDB retrieval is expected to be comparatively fast for the
    current handbook corpus.
-   Receipt processing adds a vision-model call before the claim
    decision workflow.

Potential improvements include query caching, asynchronous database
access, batched embedding generation, centralized logging, and
horizontal scaling behind a load balancer. These are future optimization
opportunities, not assumptions about the current implementation.

## 8. Configuration

The application uses the following environment variables:

  -------------------------------------------------------------------------
  Variable                                   Required Purpose
  ---------------------- ---------------------------- ---------------------
  `GEMINI_API_KEY`                                Yes Google Gemini API
                                                      access

  `LANGSMITH_API_KEY`                              No LangSmith tracing
                                                      access

  `LANGSMITH_TRACING`                              No Enables/disables
                                                      tracing

  `APP_NOW`                                        No Overrides application
                                                      time for tests;
                                                      ISO-8601 format

  `FINNACLE_DB_PATH`                               No Overrides the SQLite
                                                      database path

  `FINNACLE_MODEL_LOG`                             No Writes model-call
                                                      logs to JSONL

  `MODEL_MODE`                                     No Evaluation mode:
                                                      `live`, `record`, or
                                                      `replay`
  -------------------------------------------------------------------------

Example:

``` bash
GEMINI_API_KEY=your_api_key
LANGSMITH_TRACING=false
APP_NOW=2026-12-09T14:45:00+05:30
FINNACLE_DB_PATH=data/claims.db
MODEL_MODE=replay
```

Do not put real credentials in documentation, source control,
screenshots, or logs.

## 9. Testing and Evaluation

The test strategy combines unit, integration, end-to-end, replay, and
security tests.

  -----------------------------------------------------------------------
  Test level                          Scope
  ----------------------------------- -----------------------------------
  Unit                                Business rules, claim validation,
                                      and guardrail functions

  Integration                         Handler, agent, MCP tools, and
                                      persistence

  End-to-end                          Complete employee workflows from
                                      request to response or claim
                                      outcome

  Replay                              Deterministic CI runs using
                                      recorded model responses

  Security                            Cross-employee claim access and
                                      self-approval prevention
  -----------------------------------------------------------------------

The evaluation suite described for this project contains **16 scenarios**:
core Q&A and claim workflows, manager approval and rule-card changes,
and advanced authorization cases including:

- **14 core cases**: Q&A, receipt processing, claim workflows, manager approval
- **2 advanced security cases**:
  - `specific-other-employee-claim`: Validates employees cannot access another employee's specific claim by ID
  - `employee-cannot-approve-own-claim`: Validates employees cannot approve their own pending claims

Keep the test counts in sync with the actual test suite as it evolves.

## 10. Deployment Readiness Checklist

-   [ ] Use production authentication and session management (OAuth2/JWT
    or equivalent).
-   [ ] Enforce HTTPS/TLS.
-   [ ] Add per-employee rate limiting.
-   [ ] Move from SQLite to PostgreSQL if concurrency or availability
    requirements demand it.
-   [ ] Store secrets in a dedicated secrets manager.
-   [ ] Add centralized logs, metrics, tracing, and alerting.
-   [ ] Define database and vector-store backup/restore procedures.
-   [ ] Define retention and deletion policies for receipts and employee
    data.
-   [ ] Review access controls and manager approval-link expiry.
-   [ ] Run security, integration, and end-to-end tests in CI before
    deployment.

## 11. Repository Component Map

``` text
.
├── main.py
├── handler.py
├── guard.py
├── agent.py
├── mcp_runtime.py
├── handbook_search.py
├── receipt_flow.py
├── receipt_reader.py
├── claim_decision.py
├── claim_rules.py
├── approvals.py
├── finnacle_mcp_server/
│   └── server.py
├── handbook/
│   └── finance-policy.md
├── data/
│   ├── employees.csv
│   ├── rule_card.csv
│   ├── expense_claims.csv
│   └── claims.db
└── chroma_data/
```

------------------------------------------------------------------------

## Document Maintenance

-   **Document:** `ARCHITECTURE.md`
-   **Project:** FinnacleDesk
-   **Version:** 2.0
-   **Last updated:** December 2026
-   **Maintainer:** FinnacleDesk Development Team

Update this document whenever routes, modules, tools, storage, security
controls, or workflow states change.
