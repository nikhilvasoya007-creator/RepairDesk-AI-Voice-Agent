# Technical review rehearsal

Start with the problem. A technician needs a confirmed appointment and a usable address. Explain what could go wrong if the system guessed either.

## Walkthrough

1. **Minutes 0–3.** Open the overview. Explain why ten original visits produce five dispatchable bookings. Trace the cancellation of customer 11 and the acceptance by customer 14.
2. **Minutes 3–7.** Open agent.py. Follow the graph state for keys 1, 2 and 7. Show why an invalid choice bypasses model calls. Run an English reply and the Hindi sample. Explain the slot enumeration and the limits of the offline parser.
3. **Minutes 7–10.** Compare the inspection fee and repair quote. Point to faq.json and the exact-answer check. Explain that lexical retrieval can miss new paraphrases. Show what happens if two facts match.
4. **Minutes 10–14.** Explain why an in-memory availability check can race. Show the PostgreSQL primary key, the saved duplicate rejection, the date query and the MongoDB human queue.
5. **Minutes 14–17.** Open the two public traces. Distinguish a business handoff from an exception. Explain why retrying dispatch requires an idempotency key.
6. **Minutes 17–20.** Draw the transaction and outbox from Integration.pdf. Describe a database outage between SQL and Mongo writes. Explain which recovery steps remain proposals.

## Questions to practice without notes

- What happens if the customer reports smoke and opts out in the same sentence?
- Why is a personal API key never needed by the browser?
- Which fields would you add for multiple visits per customer? Consider a separate visit ID, call attempt ID and event ID.
- How would you evaluate a live extractor? Use held-out Hindi and English paraphrases, score individual fields and measure missed urgent cases separately.
- How would you avoid calling opted-out customers on retries? Recheck persisted consent just before dispatch and invalidate queued calls.
- What would change with real telephony? Verify webhook signatures, deduplicate retries, minimize stored personal data and obtain consent.

Use the code and tests to demonstrate each answer. Describe the limitations directly. The sample data and recorded video use offline extraction.
