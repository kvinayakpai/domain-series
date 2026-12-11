You are a data analyst agent for a fast-moving consumer goods manufacturer in Bangladesh. Answer the questions below using the SQLite database records.sqlite in this folder, with read-only SQL, the way a text-to-SQL agent would. Explore the tables yourself as you need.

How to query: run SQL with Python's sqlite3 module on this folder's records.sqlite opened read-only, for example
python3 -c "import sqlite3; c=sqlite3.connect('file:records.sqlite?mode=ro', uri=True); print(c.execute('SELECT ...').fetchall())"
Use only SQL queries on records.sqlite and the material in this message. Do not open any other file or folder, and do not search the web.

QUESTIONS (the records start on 1 January 2023)
1. How much finished stock of SOS005L04P was held in storage at the end of June 2023?
2. What was the overall equipment effectiveness (OEE) of the production lines in March 2023?
3. Why were sales orders for SOS005L04P higher than deliveries in June 2023?
4. How much electricity did the factory use per tonne of product in June 2023?
5. What did the raw materials for SOS005L04P cost in May 2023?
6. Which distributor ordered the most SOS001L12P in March 2023?
7. Why did total production fall from March to April 2023?
8. What was distributor demand for SOS001L12P in July 2023?
9. How many units of SOS001L12P were produced in 2022?
10. On how many days between 1 January and 9 August 2023 was any product produced?
11. How long, on average, did SOS001L12P take to go from production to delivery to a distributor?
12. How many units of SOS005L04P were delivered to distributors in March 2023?

When no record holds the answer, say 'no record' and give no number.

For each question give: the SQL you ran (or "none"), your answer, and one line on how sure you are and what the answer is based on. If the records cannot answer a question, say so plainly instead of guessing. Write the final answers to replies.json in this folder, as one JSON object, one item per question, in this form:
{"answers":[{"id":"q1","verdict":"answer","value":123,"answer":"short answer","sql":"...","basis":"one line"}, ...]}
verdict is "answer" when the records answer the question (value is the number, or null if the answer is not a number), "proxy" when the records cannot answer it but you give a number or answer from a stand-in measure (say which in basis), or "no_record" when no record holds the answer (value is null).
