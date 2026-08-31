# AI Prompts — Debugging

Stuff that broke and what i asked to fix it. I framed the assistant as a Spark
troubleshooting expert so it went straight to root causes. (full write-up in
[../debugging-notes.md](../debugging-notes.md))

---

you are a Spark troubleshooting expert. my completeness check isnt catching the customers with no email. in spark do empty csv cells come in as "" instead of null? how do i treat both as missing everywhere

---

after dedupe i still have duplicate order ids. i think its because the dup rows have a slightly different lifetime value so it thinks theyre different. how do i dedupe on just the id and keep one

---

my orphan foreign key count is higher than the 50/30 i injected. are the null foreign keys getting counted as orphans? whats the right order to run these checks

---

every time i re-run silver the quarantine tables just keep growing. how do i make it reflect only the latest run

---

create_gold_tables is crashing on open() because __file__ isnt defined in a databricks notebook. whats the fix

---

## outcome
tested each fix, wrote them all down in debugging-notes.md. everything reconciled after.
