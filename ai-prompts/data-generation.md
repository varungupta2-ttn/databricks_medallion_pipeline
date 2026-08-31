# AI Prompts — Data Generation

These are the prompts I actually used while making the sample data script.
I used a persona so the answers stayed practical and data-engineer focused.

---

you are a senior data engineer who specializes in building synthetic test datasets. i need some fake ecommerce data for a databricks project. write a python script that makes 3 csv files - products, customers and orders. keep them related, like orders should point to real customers and products. only use standard library no pandas pls

as that same data engineer, make it 500 products, 10000 customers and 100000 orders. unit price in orders should come from the product price, and total = qty * price

add a random seed so i get the same data every time i run it

---

now i want to add some messy data on purpose so i can clean it later in silver layer. add these:
- 50 customers with no email
- 10 duplicate customer ids
- 100 orders missing customer id
- 200 orders missing product id
- 50 orders with a customer id that doesnt exist
- 30 orders with product id that doesnt exist
- 20 duplicate order ids

for the fake customer/product ids that dont exist, make them way out of range so they never accidentally match a real one

---

make it a bit more realistic - premium customers should have higher lifetime value than basic ones. and only completed orders should have a payment date

put the csv files in the data folder (one level up from the script) and print how many rows + file size at the end so i know it worked

---

## did it work?
ran it a few times, same output every time (seed works). opened the csvs and checked the bad rows are actually there.
