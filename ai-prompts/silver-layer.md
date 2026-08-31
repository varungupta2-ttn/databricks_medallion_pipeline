# AI Prompts — Silver Layer

The silver layer took the most back and forth. I gave the assistant a data
quality expert persona so it thought carefully about edge cases.

---

you are a data quality engineer who is an expert in Spark and cleansing pipelines. i want the silver layer to do data quality checks. can we split it into separate files, one per type of check? like completeness, uniqueness, type validation, referential integrity and business logic

as that data quality engineer, dont just delete bad rows. move them to a quarantine table with a reason column so i can see what got dropped and why

---

first one - completeness. drop customers missing email or customer id, and orders missing order id / customer id / product id. quarantine them

wait its not catching the missing emails. i think empty cells in csv come in as "" not null? can you handle both

---

next, uniqueness. remove duplicate customer ids and order ids but only keep one of each

hmm the duplicates are still there. i think its because my duplicate rows have slightly different values so dropDuplicates keeps both. dedupe on just the id please, keep the first one

---

now type validation - cast the strings to proper types (int, decimal, date). if something cant cast or is negative, quarantine it. also check the segment and status values are valid. payment date can be null

---

referential integrity now. orders should only stay if their customer id and product id actually exist in the cleaned tables. use anti join for the orphans

my orphan count is too high. oh i think the null foreign keys are being counted as orphans too. should i run completeness before this?

---

last one - business logic. quantity has to be > 0, payment date only for completed orders and cant be before order date, cost cant be more than price. for total amount just recalculate it instead of dropping the row

---

write a create_silver_tables notebook that runs all 5 in order, builds the final silver tables, and prints a summary of how many rows got quarantined vs what i expected (~700)

re-running keeps adding to the quarantine tables and inflating the numbers. can you clear them at the start of each run

---

## check
compared the quarantine counts to the bad rows i injected. fixed the ordering bug (completeness first) and the numbers lined up.
