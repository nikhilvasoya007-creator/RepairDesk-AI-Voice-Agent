# RepairDesk

**[Nikhil Vasoya](https://github.com/nikhilvasoya007-creator)** · AI/ML internship project for Shramii

RepairDesk helps a repair team decide which visits are ready for dispatch tomorrow. It checks customer replies in English and Hindi, assigns available technicians and sends uncertain or urgent cases to a human. This text simulation uses synthetic customers and makes no phone calls.

[Successful booking](https://smith.langchain.com/public/fd8b1b18-97ee-4901-8849-5cdf96e773d6/r) · [Injected timeout](https://smith.langchain.com/public/bf0895aa-d497-4ba6-925a-3b45f3174963/r) · [Agent flow](Flow.pdf) · [Integration design](Integration.pdf) · [32 passing tests](evidence/tests.txt)

## Dashboard walkthrough

The demo starts with **10 appointments, 3 technicians and 4 waiting customers**. Five visits are ready for dispatch and five cases need human review.

![RepairDesk overview showing appointment counts, technician availability and the waiting list](docs/screenshots/overview.png)

### From a Hindi reply to a booking

The customer reports a broken fridge near a temple and requests 2 pm. The agent extracts the problem and landmark, converts the time to **14:00**, then checks technician availability.

![Hindi customer reply alongside the extracted JSON and booking decision](docs/screenshots/hindi-call.png)

### Filling a cancelled appointment

Customer 11 cancels. After the first three waiting customers fail to confirm, customer 14 accepts Asha’s **11:00** appointment. The two boards show the original reservations and final assignments.

![Original and final technician schedules with the cancellation and replacement explained](docs/screenshots/schedule.png)

### Reviewing urgent cases

A burning smell goes to the top of the review queue. The operator can read the original reply, the reason for escalation and the conversation log.

![Human review queue with the urgent appliance report and its transcript](docs/screenshots/review.png)

## Technology stack

| Technology | Role in RepairDesk |
|---|---|
| Python 3.12 and LangGraph | Route each call through confirmation, detail collection, scheduling and human handoff |
| LangChain and Pydantic | Build prompts and validate structured English and Hindi responses |
| Retrieval-augmented generation (RAG) | Match bilingual phrases against [10 FAQ and pricing entries](faq.json) and escalate unsupported questions |
| PostgreSQL | Store visits and responses, enforce unique technician slots and query tomorrow’s schedule |
| MongoDB | Store transcripts, extracted fields and decision logs for review |
| LangSmith | Trace a successful booking and an injected dispatch timeout |
| HTML, CSS, JavaScript and Python’s HTTP server | Run the interactive dashboard locally |
| Docker Compose and unittest | Define the database services and run regression checks |

The screenshots show offline mode with deterministic extraction and a simulated LangChain chat model. The optional OpenAI integration has not been tested live. [Saved database checks](evidence/database.json) cover real PostgreSQL and MongoDB servers.

**Contributor** · [Nikhil Vasoya (@nikhilvasoya007-creator)](https://github.com/nikhilvasoya007-creator) — project development, testing and documentation.

## Run locally

Use Python 3.12. In Windows PowerShell, open the folder containing agent.py.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe -X utf8 -m unittest -v
.\.venv\Scripts\python.exe -X utf8 demo.py
.\.venv\Scripts\python.exe web_demo.py
~~~

Open [the dashboard](http://localhost:8501). Stop with Ctrl+C. On macOS or Linux, use python3.12 to create the environment and .venv/bin/python for the remaining commands. The standard demo needs no credentials. For a terminal conversation, run play.py. For reproducible tests use LIVE_MODEL=0.

The overview reruns the fixed batch in memory. The simulator has a separate practice schedule per browser tab. Refresh resets it. Each simulated call represents a different customer. The Evidence tab displays saved checks. It never connects the browser to your databases.

Try “My fridge is leaking by City Mall. Please come at 2 pm.” or “फ्रिज खराब है, मंदिर के पास, दोपहर २ बजे”. Ask “What is the visit fee?” and then “How much will the repair cost?” to compare a grounded response with a handoff.

## Decisions and evidence

| Case | Input | Outcome |
|---|---|---|
| 1 | Key 7 | Log invalid key and explain options |
| 2 | Silence | Record a retry decision |
| 3 | Confirmation withdrawn | Ask a person to verify a new date |
| 4 | Sometime after lunch | Review without guessing a time |
| 5 | 09:00 full | Refer for alternatives |
| 6 | Burning smell | Urgent handoff |
| 7 | Repair cost | No supported quote, refer to a person |
| 8 | Do not call again | Suppress further calls |

[Batch output](evidence/results.txt) · [Transcripts](evidence/calls.json) · [Ten JSONL examples](training.jsonl)

* **Graph.** In agent.py, the call node records the key or silence. Only keys 1 and 3 reach the detail node. LangChain builds the prompt and validates structured output through Pydantic. The decision node routes unresolved cases to the human node. The board is copied before allocating a slot.
* **Extraction.** Offline mode uses a deterministic bilingual parser and FakeListChatModel. It recognizes selected phrases, landmarks, numeric times and Hindi digits. It can miss paraphrases. Missing fields, ambiguous times and extraction errors go to review. The ten JSONL pairs are examples, with no training step.
* **Retrieval.** The detail node matches English and Hindi phrases against ten local facts in faq.json. Exactly one supported fact can be returned. A response must match it verbatim. Ambiguous hits and unsupported questions fall back to review. A known answer returns the collect action. Collecting another turn, scheduling retries and delivering alerts are outside this single-turn simulation.
* **Scheduling.** The batch starts with ten distinct reservations. Each original reservation is reconsidered when its customer responds. Confirmed visits form the dispatch board. Only explicit cancellations and successful moves make old slots eligible for FIFO waitlist offers. Unresolved visits are excluded from dispatch. Customer 11 releases Asha at 11:00. After three unsuccessful offers, customer 14 takes that seat. Customer 10 moves to 14:00.
* **Opt-outs.** The batch writes the suppression flag to PostgreSQL. A graph invocation with suppressed=True skips the call. A production caller must read that flag before initiating contact. Combined hazard and stop requests also alert the human queue.

## Database demo

Use a fresh, isolated database for each batch. The schema models one visit per customer in this batch. Repeated imports into the same tables reject duplicate keys. The compose credentials are for local mock data only. With Docker running, copy .env.example to .env once and start both services.

~~~powershell
docker compose up -d
docker compose exec postgres pg_isready -U postgres
docker compose exec mongo mongosh --quiet --eval 'db.runCommand({ping:1})'
.\.venv\Scripts\python.exe -X utf8 demo.py --db --export
Get-Content tomorrow.sql | docker compose exec -T postgres psql -U postgres -d repair
docker compose exec mongo mongosh repairdesk --eval 'db.calls.findOne({_id:6})'
docker compose exec mongo mongosh repairdesk --eval 'db.calls.find({human:true},{id:1,reason:1})'
docker compose stop
~~~

Wait for both readiness checks to succeed before importing. The standard demo uses mongomock and a memory schedule. The server check in [database.json](evidence/database.json) was run against temporary local PostgreSQL 19 and MongoDB 7.0.14 instances. The supplied Compose configuration targets PostgreSQL 16 and MongoDB 7. That specific Compose setup was not run.

* [PostgreSQL schema](schema.sql) preserves relational identities and enforces one technician per time slot through PRIMARY KEY (tech, day, slot). UNIQUE (day, id) blocks a second booking for a customer. The server test tries to insert a different customer into an occupied slot inside a savepoint and records the rejected constraint. [Tomorrow’s query](tomorrow.sql) uses India time and orders by technician. Rerun the export to refresh dated fixtures.
* MongoDB stores variable-length conversations, extracted fields and decision logs together. [Example document](evidence/document.json) includes the urgent transcript. The human query returns IDs 3, 4, 5, 6 and 7. SQL commits before the MongoDB writes. The one-page design describes outbox recovery for partial failures.
* Optional PGlite replay uses npm install --no-save @electric-sql/pglite and node verify.mjs after demo.py --export.

## Models and tracing

The two public links above are earlier offline fixture runs. Both graphs completed the same booking. The second dispatch wrapper deliberately raised TimeoutError to demonstrate a failed execution. A human referral is a valid graph result.

Set LANGSMITH_API_KEY privately in .env and run traces.py using the virtual environment to create private runs. Passing --share creates and publishes a new synthetic pair. Keep .env out of source control.

Optional live mode for demo.py, play.py and traces.py uses LIVE_MODEL=1, OPENAI_API_KEY and an optional MODEL name. This sends mock replies to OpenAI and may incur charges. Live inference was not verified. The browser always forces offline mode. The handoff is a recorded decision and the integration APIs in the design are proposals.
