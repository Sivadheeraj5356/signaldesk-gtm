# SignalDesk

Research accounts, qualify leads and prepare personalized outreach. The workflow keeps a human approval step before sending.

[Open SignalDesk](https://signaldesk-gtm.vercel.app/) · [First steps](#first-steps) · [Contributing](#contributing)

## First steps

### Review a campaign

Start with a company description, inspect the sources behind each account and check suppression rules before preparing a draft.

### Test without sending

Use synthetic contacts and a disconnected mailbox. Live Gmail access depends on the OAuth audience, scopes and account permissions.

## Sign-in and recovery

Email sign-in and account creation use separate password rules. New accounts require at least ten characters. Switching modes clears the password while retaining the email address. The Google option only appears on configured hosts.

A timed-out sign-up can still have reached the server. Try signing in before repeating registration. If Google denies access during OAuth testing, check the consent audience and approved test users. Do not share login codes or credentials in issues.

## Server deployment (v0.4)

Use `render.yaml` on a free Render web service with a **separate durable PostgreSQL database** (for example a dedicated free Supabase project). Set these private environment variables in your host, never in Git:

- `SIGNALDESK_MODE=server`
- `SIGNALDESK_ORIGIN=https://your-actual-host` (exact public HTTPS origin). On Render, leaving it empty uses Render's actual `RENDER_EXTERNAL_URL`.
- `SIGNALDESK_PASSWORD` (at least 16 characters, randomly generated recommended)
- `DATABASE_URL` (TLS PostgreSQL connection string, session-mode pooler supported)
- `PGSSLROOTCERT` optionally points to your database CA. Default `supabase-ca.crt` is the public Supabase root downloaded from its dashboard. For another provider use its trusted CA or `system`; verification is never disabled.

Install `pip install -r requirements.txt`; start `python server.py`. The process binds `0.0.0.0:$PORT` only in server mode. It refuses startup if HTTPS origin, password or durable storage configuration is missing. The host must terminate HTTPS. Do not expose the Python port directly without TLS. Health probe: `/healthz`.

Server mode adds a sign-in screen, opaque 12-hour sessions stored as hashes, HttpOnly/Secure/SameSite cookies, same-origin and CSRF checks, password-rotation session invalidation, a login-attempt cap, and no-store responses. It is one owner's workspace, **not multi-tenant SaaS**. Do not give unrelated customers access to the same password. There is no public signup, email login or password-reset flow. Change the host environment password to rotate access. Keep a backup outside the host before changing database settings.

SQLite remains available on a real persistent volume: `docker compose up --build -d` after setting `SIGNALDESK_ORIGIN` and `SIGNALDESK_PASSWORD`. Compose binds only loopback; put a TLS reverse proxy in front. Initialize `/data` ownership for UID 10001 if your volume requires it. Never set `SIGNALDESK_PERSISTENT_DISK=1` on ephemeral storage: it is an operator assertion, not a durability detector.

Free-host limits matter: Render sleeps after 15 minutes of inactivity and may take about a minute to wake. Its free filesystem is ephemeral, so do not use local SQLite there. Supabase free databases can pause after a week of inactivity, are limited to 500 MB and have no free automatic backups. Export backups regularly. This is a no-cost personal pilot, not an always-on SLA. Quota exhaustion can stop service. No paid tiers, trials or card are required by the intended route. Verify current host terms before enabling it.

Jobs interrupted by a restart are marked interrupted; completed account work remains. There is one process/worker: do not horizontally scale this build. Managed free compute does not have a configured AI model. Template scoring/drafting and public homepage research work without paid APIs; AI stays explicitly disabled unless you install a model on compute you control. The local GGUF/Ollama options below do not magically access your laptop from a hosted server.

## Optional local mode

Python 3.10+: `python3 server.py`. No database server, account, card or key needed. It binds `127.0.0.1:8787` and retains local Host/Origin checks. Existing local SQLite workspaces are unchanged; no private workspace is automatically migrated to the hosted database.

## Evidence before execution.

A server-ready GTM preparation product for turning account lists into scored, reviewable distribution drafts. Original software, inspired by the workflow category, not a Clay clone or a claim of feature parity. SignalDesk is a provisional working name.

## Local quick start

Python 3.10 or newer. No Python packages, API keys, credit card or cloud service required for the default template mode.

```sh
python3 server.py
```

Open **http://127.0.0.1:8787**. Click **Try sample data**, then **Run workflow**. Samples are explicitly fictional and use reserved `.example` domains.

1. Import your CSV or add an account. Normalize and deduplicate by domain.
2. Configure your industry, region, team-size bounds, offer and call to action in Workflow.
3. Run the pipeline. Each record gets a step-by-step scoring trace.
4. Open drafts, check evidence, edit the words and mark individual records reviewed.
5. Export reviewed, non-suppressed drafts as CSV. Nothing is sent.

## What works

| Capability | Status |
| --- | --- |
| CSV import, quoted fields/newlines, validation, atomic rejection | Implemented and tested |
| Domain normalization, deduplication, individual account creation/deletion | Implemented and tested |
| Configurable ICP scoring, source-presence points and readable traces | Implemented and tested; deterministic, not AI |
| Public homepage research, robots checks, bounded HTML, timestamp/hash | Implemented; actual example.com and Clay homepages fetched, not independent fact verification |
| Manual account evidence note + source URL | User-supplied, not independently verified |
| Email, LinkedIn and partnership templates, editing, suppression and review gate | Implemented and tested |
| Distribution experiment board, manual funnel metrics and learning log | Implemented and tested, no automatic publishing/tracking |
| Durable asynchronous batch research -> scoring -> drafts, cancellation and restart recovery | Implemented and tested |
| SQLite persistence, workspace JSON backup/validated atomic restore, run snapshots and CSV export | Implemented and tested |
| Local GGUF AI value question | Actual Qwen 2.5 1.5B Q4 inference tested; optional install, human review required |
| Local Ollama generation | Optional adapter implemented; Ollama-specific path not live-tested |
| Company profile onboarding (name, website, details, LinkedIn URL) feeding the playbook | Implemented |
| Lead discovery from one public source page, and ICP-driven discovery through free public JSON APIs (Brave only when the operator sets a key) | Implemented; candidates stay unverified until researched |
| Contact discovery from the company's own published pages (mailto, tel, LinkedIn links, visible emails), each with source URL and status | Implemented; no guessing as fact, no paid data tools, no private LinkedIn scraping |
| Outreach sequences (initial, follow-up, meeting request) with per-step review, dry-run plan and manual outcome marks | Implemented and tested |
| Sending through each workspace's own Gmail connection (OIDC identity, minimal scopes, encrypted tokens) behind a recorded approval; dry-run is the default | Implemented; needs the operator's Google OAuth client, and a real send needs the owner's approval |
| Meeting booking: recipient books via your scheduling link, or Cal.com API v2 when a key is configured | Implemented; Cal.com untested live without a key |
| Multi-user workspaces (email/password and Google sign-in, owner-granted access, per-workspace data isolation) | Implemented and tested |
| Free-tier cloud drafts (Gemini, Groq, OpenRouter) | Implemented; needs an operator key, template drafts otherwise |
| Email verification services, paid enrichment waterfalls, CRM sync, scheduled sends, automated analytics | Not implemented |
| Server hosting | HTTPS deployment on Vercel (Render as backup) with durable PostgreSQL |

## Optional real local AI

Template mode works with no dependencies. For real local inference, install the optional CPU runtime separately:

```sh
python3 -m pip install llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu
```

Download `qwen2.5-1.5b-instruct-q4_k_m.gguf` from the official [Qwen model repository](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF), then run:

```sh
SIGNALDESK_GGUF=/absolute/path/to/qwen2.5-1.5b-instruct-q4_k_m.gguf python3 server.py
```

Enable local AI in Workflow and save before running. Tested with llama-cpp-python 0.3.36 and that Qwen model: real inference completed in about five seconds on the test machine for one fictional account. Timing depends on hardware. No model weights are bundled. Model license is Apache 2.0 per its official repository; runtime license is MIT per its documentation. These are third-party components, not original project assets.

AI is intentionally narrow: it suggests one value question from the seller offer. It does **not** invent account facts or write a whole personalized email. The rest of the draft is a deterministic template. The initial small-model full-email experiment confused sender/recipient and added claims, so that approach was rejected. Even a bounded question can be poor or incorrect. Human review is required. Format checks reject incomplete output; they are not semantic truth guarantees.

Alternative, unvalidated Ollama path: start an already-installed model, then `SIGNALDESK_ENABLE_OLLAMA=1 SIGNALDESK_MODEL=qwen2.5:1.5b python3 server.py`. This calls only `http://127.0.0.1:11434/api/generate`. No cloud provider or API key is used. Account research is not passed to the model; only the seller offer is used for the question. The app fails visibly in run history rather than silently falling back.

## Public homepage research

Open an account, then **Research public homepage**. This replaces evidence with a text excerpt, title, timestamp, URL and SHA-256 content hash; it clears the draft, score and review. It does not independently verify the page's claims.

Research is a single explicit action, not a crawler or scheduler. Only the company's HTTPS homepage is requested, after robots.txt checks. Private/reserved IPs, mixed DNS answers, credentials in URLs, non-443 ports, cross-host redirects and oversized pages are rejected. Connections are pinned to the validated IP with TLS hostname verification. No cookies, JavaScript execution, login, API keys or contact discovery. Email addresses and phone-like strings are removed from the visible excerpt. Limits: 500 KB/page, 8-second socket connection/read timeout inside a separate worker process killed at a 25-second total deadline, covering DNS and slow response bodies, two same-host redirects, one research request/domain/minute. Sites requesting crawl delay, failing robots policy checks or needing browser rendering should use manual evidence instead. A failure preserves previous evidence.

## CSV format

Required columns: `company,domain`.

Optional: `industry,region,size,contact,evidence,source,suppressed`.

```csv
company,domain,industry,region,size,contact,evidence,source,suppressed
Northstar Demo,northstar.example,SaaS,India,48,,Fictional signal: growing sales team,https://northstar.example/news,false
```

Maximum 500 records per import, 2 MB CSV client limit, 10 MB HTTP JSON request limit. `size` is a nonnegative integer or blank. `source` must be an HTTP(S) URL. `suppressed` accepts true/1/yes. Missing fields earn no matching points. Source presence is not verification or confidence. No emails are guessed or validated.

## Safety and data

- Local mode binds loopback; server mode uses exact configured HTTPS Host/Origin plus owner sessions and CSRF checks. No CORS allowance. Workspaces are isolated per account; keep the free-tier limits in mind.
- SQLite stays in `signaldesk.sqlite3`, or set `SIGNALDESK_DB` to another path. Do not commit your database or exported prospect data. Back up the database with the server stopped.
- No telemetry, trackers, remote fonts, delivery credentials or send endpoint. Public homepage fetching happens only when explicitly requested. No background scraping or contact collection. Source links can still lead to unsafe content.
- Edits, settings changes and reruns reset review marks. Suppressed records are excluded from drafts and exports. Changing suppression also resets review.
- CSV output protects spreadsheet formula prefixes. HTML views escape imported text. A user-supplied source link is not automatically safe: review the destination before opening it.
- Export approval is local workflow state, not contact permission, legal advice, email validation or approval to send. Honor opt-outs, privacy rules, marketing rules and platform terms before using data elsewhere.
- No auto-retention policy or database encryption. Keep the machine and backups secure. Local administrators can access stored data.

## Tests

```sh
python3 -m unittest -v
# Optional actual model test:
SIGNALDESK_GGUF=/path/to/model.gguf python3 -m unittest test_ai -v
# Optional browser test, requires Node.js and Chrome:
npm install
npm run test:e2e
# Optional real public-fetch + local-model UI integration:
SIGNALDESK_GGUF=/path/to/model.gguf npm run test:integration
```

52 Python unit/API/job/restore/auth tests plus one opt-in actual-model test cover scoring, dedupe, atomic imports, quoted CSV, persistence, opt-in AI failures, review invalidation, suppression, export safety, validation and HTTP origin/content-type boundaries. Browser E2E covers import, run, review/export gate, edit invalidation, reload persistence, search/filter, suppression, configuration, run traces, experiment create/update, manual launch guard and funnel arithmetic and all seven views at 320px/390px. Actual public-research + AI browser integration also passed: example.com homepage capture, provenance display, local GGUF inference, partnership draft, desktop and 320px review UI. No real contacts or sends are used. Set `CHROME_PATH` if Chrome is not at `/usr/bin/google-chrome`. Optional dependencies and model files need their own installation; the base app remains dependency-free.

The 0.3 UI uses original deep-navy navigation, a compact operational layout, clearer pipeline hierarchy, review states and responsive account cards. No external fonts/assets or analytics are loaded.

## Architecture

`server.py`: HTTP API, SQLite/PostgreSQL storage, scoring, pipeline, templates and optional Ollama adapter.

`index.html`: dependency-free responsive application UI.

`backup.py`: strict validation and atomic restore. `jobs.py`: durable batch worker. `research.py`: bounded public homepage research. `test_server.py`: standard-library tests. `test_ai.py`: opt-in real GGUF inference test. `e2e.cjs`: optional Playwright browser test.

## Automated account preparation

In Automation, select 1-25 accounts, optionally refresh their public homepage evidence, then start a batch. The durable job snapshots the playbook, runs research -> scoring -> draft preparation sequentially, skips suppressed accounts, and records per-account results. Research failure preserves that account and skips draft regeneration instead of silently using stale evidence. Jobs continue while the server runs, even with the browser closed. The UI refreshes active job status every three seconds; that workspace refresh does not re-fetch external websites. Server restart marks unfinished jobs interrupted, with no automatic retry. Cancel stops between steps; an in-flight request or local inference can finish first. Workspace writes are rejected while a batch is active to avoid racing edits against generated drafts.

Workspace backup downloads account data, playbook, experiments, recent run traces and recent job history as JSON. Treat it as private prospect data; do not upload it to GitHub. Restore accepts SignalDesk JSON only, with explicit REPLACE confirmation. It validates every account, domain, flag, playbook and experiment count before one atomic database replacement. Invalid input leaves data unchanged; transaction failure rolls back deletions/inserts. Scores and review marks reset; drafts become restored-unverified; fetched research metadata is omitted and the evidence note/source are retained as unverified manual evidence; experiment stages reset to idea. Run/job history is not restored. Download the current backup before destructive replacement. For full SQLite recovery, stop the server and back up the database file.

## Distribution experiments

The Experiments board stores marketing hypotheses, channel, content draft, manual launch state, manually entered impressions/responses/conversions and learning notes. Response rate = responses / impressions; conversion rate = conversions / responses. Zero denominators show no data. Counts must satisfy conversions <= responses <= impressions. Marking launched requires confirmation that you took the action outside the app. No publishing, tracking pixel or analytics service is connected. This is a simple funnel record, not unique-user attribution.

## Product direction

The first wedge is a trustworthy account-to-draft loop. Further work: deeper source retrieval, better evaluated AI, configurable workflow nodes, explicit provider cost controls, CRM adapters, consent-aware approved delivery and outcome feedback. Those are future work, not working features today.

Category references, checked October 20, 2026: [Clay workflows](https://www.clay.com/workflows), [Clay developer workflow guide](https://developers.clay.com/use-cases/run-gtm-workflows). These were used for category understanding only; no Clay source code, assets or branding were copied.

## Contributing

Include a minimal reproduction, expected behavior and the checks you ran. Use synthetic inputs and remove credentials from examples. For changes to the workflow above, show the result before and after the change.
