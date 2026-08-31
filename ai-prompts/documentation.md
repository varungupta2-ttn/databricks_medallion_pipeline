# AI Prompts — Documentation

Prompts i used to get the docs written. I used a technical-writer persona so the
docs read clearly for a reviewer.

---

you are a technical writer who specializes in data engineering documentation. write a readme for my databricks medallion project. explain bronze/silver/gold with a diagram, show the folder structure, how to run it step by step, a table of the data quality issues, and the tech stack

---

write design-notes.md - why medallion, what each layer is responsible for, the main decisions i made, and how idempotency works. also data-model.md with an ER diagram and the schemas for all 3 layers

---

write data-quality-strategy.md - explain the 5 quality checks, the validate then split then quarantine idea, what order they run in and why, and a section reconciling against the ~700 bad rows

---

write requirements-analysis.md (requirements, data volumes, acceptance criteria) and tool-workflow.md for the part A ai workflow section

---

last thing - write reflection.md, a final ai usage summary, candidate-info.md and the database setup + seed notes

---

## note to self
kept all the docs linking to each other so its easy to jump around. made sure the numbers stay consistent with the actual code.
