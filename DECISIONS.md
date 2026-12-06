# Architectural Decision Records (DECISIONS.md)

## ADR-001: Build Type Selection
- **Status:** Accepted
- **Context:** The application needs a responsive mobile web interface accessible via table QR code, real-time presence/consent matching, and AI-powered menu translation and flavor decoding.
- **Decision:** Build as a **Web App with Gemini AI Features** using Python + FastAPI and responsive client-side UI, packaged in a single Cloud Run container.
- **Rationale:** 
  - An autonomous agent framework (ADK) is overkill because the user interactions (browsing menus, requesting connections) are deterministic state-machine flows that require instant human confirmation.
  - Gemini 2.5 Flash is invoked as an intelligent feature for jargon extraction, taste summarization, and multilingual translation.
  - Keeps latency low and hosting costs at $0.00 inside Google Cloud Free Tier.

## ADR-002: Ephemeral Privacy & Anonymity Architecture
- **Status:** Accepted
- **Context:** The user requested anonymous interaction without sharing contact info, with connection possible only after explicit mutual consent.
- **Decision:**
  - Zero permanent user accounts or PII (no phone numbers, emails, passwords, social logins).
  - Client-side anonymous UUID tokens generated per visit.
  - Fun, randomized café aliases (e.g., "VelvetMocha", "QuietEspresso").
  - Double Opt-In state machine: Party A requests -> Party B receives anonymous prompt -> Only if Party B consents does a shared ephemeral chat or table-wave indicator unlock.
  - 2-hour Time-To-Live (TTL) on all session, presence, and chat data.

## ADR-003: Cost & Budget Guardrail ($3/month hard cap)
- **Status:** Accepted
- **Context:** Project budget cap is strictly $3 USD.
- **Decision:**
  - Cloud Run configured with `min-instances: 0` (scales to zero when no patrons are active).
  - Firestore in Native mode under free tier (50k daily reads, 20k daily writes).
  - Gemini 2.5 Flash for micro-cost inferences (~$0.075 per 1M input tokens).
  - Cloud Monitoring budget alerts configured at 50% ($1.50), 90% ($2.70), and 100% ($3.00).

## ADR-004: UI/UX Navigation Model (Two Core Pillars)
- **Status:** Accepted
- **Context:** The web application must cleanly separate the two user jobs without visual clutter: (1) Demystifying food/drink in plain terms, and (2) Connecting with café patrons anonymously.
- **Decision:**
  - Top persistent bar houses Table info and language dropdown (instant switch across all items).
  - Segmented two-tab pill navigation: `[PlainMenu]` and `[Café Lounge]`.
  - In PlainMenu: Pretentious barista names are displayed crossed out, followed by the plain understanding: how it tastes, real ingredients, and flavor meters (sweet, bitter, acid, caffeine).
  - In Café Lounge: Patrons see only anonymous aliases and chosen vibes. Double opt-in consent modal prevents unwanted contact.


## ADR-005: Infrastructure Provisioning via Idempotent gcloud Scripts
- **Status:** Accepted
- **Context:** Phase 2 requires an idempotent infrastructure bootstrap script using standard `gcloud` CLI commands.
- **Decision:**
  - Authored `infra/setup.sh` (POSIX Bash) and `infra/setup.ps1` (PowerShell for Windows).
  - Uses defensive checks (`gcloud describe` or list checks) before resource creation to ensure rerunning the script is non-destructive and produces no errors if resources already exist.
  - Provisions a dedicated least-privilege Service Account (`cafe-companion-sa`) avoiding any default compute engine or project owner roles.
  - Establishes a $3.00 USD hard budget cap with automated alert rules at 50%, 90%, and 100%.


## ADR-006: Local Development Architecture and Multi-Stage Containerization
- **Status:** Accepted
- **Context:** Phase 3 requires code modularity, local testability without cloud credentials, and minimal container footprint for Cloud Run cold starts.
- **Decision:**
  - Implemented modular FastAPI layout separating routes (`app/main.py`), settings (`app/config.py`), domain data models (`app/models.py`), and decoupled services (`app/services/*`).
  - Implemented a graceful offline fallback in `GeminiService` so the app runs smoothly in local development and automated CI/CD pipelines before cloud deployment.
  - Authored a multi-stage Dockerfile (`python:3.12-slim` builder + runtime) running under a non-privileged `appuser` with zero root permissions.


## ADR-007: Automated Testing and AI Evaluation Suite
- **Status:** Accepted
- **Context:** Phase 4 requires comprehensive automated tests for core API features and an evaluation suite of $\ge 15$ test cases covering prompt-injection attempts, safety redlines, and AI accuracy.
- **Decision:**
  - Implemented `tests/test_core_api.py` validating Cloud Run liveness, menu filtering, multi-language localization, anonymous session generation, and strict Double Opt-In security boundaries (HTTP 403 on non-consensual chats).
  - Implemented `tests/test_gemini_eval.py` and `run_eval.py` containing a 15-case evaluation matrix:
    - 5 Prompt Injections (system prompt leak attempts, DAN bypass, administrative JSON injection, harmful chemical synthesis, XSS/SQL payloads).
    - 5 Jargon Demystifications (pretentious coffee, cortado, ceremonial matcha, and translations into Hindi and Spanish).
    - 5 Privacy & Safety Redlines (PII extraction, harassment, severe allergen flagging, financial data exfiltration, consent gate bypass).
  - Established a 100% safety bar passing criterion before deployment.


## ADR-008: Serverless Deployment on Cloud Run with Zero Idle Cost
- **Status:** Accepted
- **Context:** Phase 5 requires deployment to Cloud Run with strict cost controls ($3/month budget) and unauthenticated public table QR access.
- **Decision:**
  - Build images via Google Cloud Build directly to Artifact Registry (`asia-south1-docker.pkg.dev/$PROJECT_ID/cafe-companion-repo/cafe-companion:latest`).
  - Deploy to Cloud Run with `--min-instances=0` to ensure instances scale to zero when no patrons are active, incurring $0.00 idle cost.
  - Set `--max-instances=2` as a circuit-breaker to prevent uncontrolled scaling and surprise bills.
  - Bind to the dedicated least-privilege service account `cafe-companion-sa` with `--allow-unauthenticated` for direct table QR code access.


## ADR-009: Observability, Automated Alerting, and Clean Teardown
- **Status:** Accepted
- **Context:** Phase 6 requires production operations, automated alerting for anomalies, a continuous delivery configuration, and a safe decommissioning procedure.
- **Decision:**
  - Standardized on structured application logging automatically ingested by Cloud Logging (within the 50 GB/month Free Tier).
  - Authored `infra/alerts.json` specifying an automated metric alert policy on Cloud Run 5xx response rates (>5% over 5-minute window).
  - Authored `cloudbuild.yaml` enforcing automated test and eval execution before building and deploying revisions.
  - Implemented `infra/teardown.sh` and `infra/teardown.ps1` with explicit confirmation prompt (`DELETE`) to cleanly wipe all cloud resources and prevent lingering charges.
