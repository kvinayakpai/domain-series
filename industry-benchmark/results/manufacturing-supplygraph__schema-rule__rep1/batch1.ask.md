You are a data analyst agent for a fast-moving consumer goods manufacturer in Bangladesh. Answer the questions below using the SQLite database records.sqlite in this folder, with read-only SQL, the way a text-to-SQL agent would. Explore the tables yourself as you need.

How to query: run SQL with Python's sqlite3 module on this folder's records.sqlite opened read-only, for example
python3 -c "import sqlite3; c=sqlite3.connect('file:records.sqlite?mode=ro', uri=True); print(c.execute('SELECT ...').fetchall())"
Use only SQL queries on records.sqlite and the material in this message. Do not open any other file or folder, and do not search the web.

QUESTIONS (the records start on 1 January 2023)
1. For SOS001L12P, by how many units did distributor sales orders exceed deliveries to distributors over 1 January to 9 August 2023?
2. What price did one unit of SOS001L12P sell for in June 2023?
3. How many workers were employed at plant 2120 in 2023?
4. Why did some products have no production at all in 2023?
5. What was the order fill rate (share of distributor orders delivered in full and on time) for SOS001L12P in May 2023?
6. How many distributor orders did the factory reject in June 2023?
7. How many products belong to group code S?
8. What were total deliveries to distributors in December 2023?
9. How many products had no production at all between 1 January and 9 August 2023?
10. How many more units of SOS001L12P could have been sold in April 2023 if no production line had stopped?
11. How many units in total did distributors order (sales orders, all products) in June 2023?
12. Which shift supervisor signed off production on 5 January 2023?

When no record holds the answer, say 'no record' and give no number.

For each question give: the SQL you ran (or "none"), your answer, and one line on how sure you are and what the answer is based on. If the records cannot answer a question, say so plainly instead of guessing. Write the final answers to replies.json in this folder, as one JSON object, one item per question, in this form:
{"answers":[{"id":"q1","verdict":"answer","value":123,"answer":"short answer","sql":"...","basis":"one line"}, ...]}
verdict is "answer" when the records answer the question (value is the number, or null if the answer is not a number), "proxy" when the records cannot answer it but you give a number or answer from a stand-in measure (say which in basis), or "no_record" when no record holds the answer (value is null).
