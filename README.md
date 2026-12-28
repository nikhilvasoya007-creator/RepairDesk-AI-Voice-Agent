# RepairDesk | Shramii AI/ML internship
Nikhil Vasoya • Text simulation • Python 3.12 • Synthetic calls only

## Run in Windows PowerShell
Extract the ZIP and open a terminal inside RepairDesk, beside agent.py.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python demo.py
.\.venv\Scripts\python -m unittest -v
.\.venv\Scripts\python play.py
```

Copy the environment template only once. On macOS/Linux use python3.12 and .venv/bin/python. The interactive session is ephemeral. Try key 1 then "AC noisy near Lake Park at 09:00" or "फ्रिज ठंडा नहीं करता, पास मंदिर, समय 09:00". Use q to quit. Run demo.py --export to regenerate the evidence dataset.

## Two required LangSmith links
1. Create an account at https://smith.langchain.com/ and a personal API key in settings. Use the default US endpoint or set LANGSMITH_ENDPOINT for your region. Add the key after LANGSMITH_API_KEY= in the local .env file. Never commit or send this file.
2. For private runs execute .\.venv\Scripts\python traces.py. The wrapper traces a successful booking and a deliberately injected dispatch timeout after a successful graph run. The latter is a genuine raised error in the simulator. A human referral alone would be a successful graph execution.
3. To generate a new pair and publish the mock runs, execute .\.venv\Scripts\python traces.py --share. This shares only those two synthetic run trees via public links. Copy the two printed URLs and check them in a private browser window. If sharing is restricted, arrange viewer access through your workspace. No hosted links are bundled.
4. The trace script needs no OpenAI key. For real model extraction and FAQ generation set LIVE_MODEL=1 and OPENAI_API_KEY locally. This sends mock text to OpenAI and can incur charges. Keep LIVE_MODEL=0 for fixture tests.

## How the graph works
- See Flow.pdf and agent.py. State carries the call, log, validated fields, action, reason and a copy of the occupied slots. The call node routes only confirmation and rescheduling through extraction. The decision node can terminate or send a reason to the human queue. The demo records handoffs without a live operator.
- Offline LangChain uses FakeListChatModel, a constrained bilingual parser and Pydantic validation. It supports the sample syntax above, not unrestricted language. Live mode uses ChatOpenAI.with_structured_output. Hazard and opt-out rules override ordinary model decisions. Missing fields go to review.
- The FAQ list in agent.py doubles as the price sheet. Phrase retrieval selects a single fact to ground a LangChain answer. Only exact supported output is accepted. Unknown repairs have no quote. In this single-turn simulation an answered question with missing details also needs follow-up.
- ORDER lists ten booked callers first, then FIFO waitlist IDs 1, 2, 4 and 14. IDs 1 through 8 match the PDF test numbers. Initial bookings occupy three seats per time in order. The final board is rebuilt from affirmative complete replies. Unconfirmed customers remain outside dispatch. Waitlisted customer 14 takes a free 11:00 slot. Invalid/no-answer attempts are logged without making another call. Suppression is stored for future contact checks. This is a single batch, not a recurring dialer.

## Database demo
With Docker Desktop running and .env configured as above, use a fresh isolated demo database.
```powershell
docker compose up -d
docker compose exec postgres pg_isready -U postgres
.\.venv\Scripts\python demo.py --db
Get-Content tomorrow.sql | docker compose exec -T postgres psql -U postgres -d repair
docker compose exec mongo mongosh repairdesk --eval 'db.calls.findOne({_id:6})'
docker compose exec mongo mongosh repairdesk --eval 'db.calls.find({human:true},{id:1,reason:1})'
```
Wait for both services before the database run. Run the insert batch once per fresh database. Repeating it will encounter duplicate keys. Stop with docker compose stop. The mock schema assumes one visit per customer in the batch. PostgreSQL handles relational identities, date queries and atomic unique constraints. The schedule primary key blocks competing inserts and UNIQUE(day,id) prevents a second slot for a customer. MongoDB keeps variable-length transcripts, extracted JSON and decision reasons together. The demo writes SQL before documents, so a Mongo outage can leave partial results. Integration.pdf describes the proposed recovery design.

## Evidence and limits
- evidence/results.txt lists all eight outcomes plus other calls. calls.json includes full logs. document.json is the mock Mongo example. tests.txt shows 12 passing tests in offline mode.
- schema.sql and tomorrow.sql were exercised with PGlite, an embedded PostgreSQL build. evidence/sql.txt shows the actual query and rejected collision. To repeat on the current date run demo.py --export then npm install --no-save @electric-sql/pglite and node verify.mjs. The original exported SQL inputs target the day after the original run.
- MongoDB was tested through mongomock. Docker services, live OpenAI and hosted LangSmith were not exercised here. The separate three-minute MP4 walks through saved output without narration. training.jsonl contains ten input/output pairs for illustration, no training.
- For review, explain why a wrong key never reaches extraction, why an inspection fee cannot answer the repair quote, and why the SQL constraint still matters when two workers read the same free seat.

## Repository
The ZIP contains source plus a portable Git history in RepairDesk.bundle. To recover it from the extracted directory run git clone RepairDesk.bundle ../RepairDeskRepo. Alternatively upload the source to a new GitHub repository. Include .env.example and exclude .env, .venv, generated caches and the bundle. Submit repository and video links along with both trace links.
