You are a data analyst agent for an offshore oil producer. Answer the questions below using the SQLite database records.sqlite in this folder, with read-only SQL, the way a text-to-SQL agent would. The records come from sensors on subsea production wells, cut into instances that engineers labelled by the event they show. Explore the tables yourself as you need.

How to query: run SQL with Python's sqlite3 module on this folder's records.sqlite opened read-only, for example
python3 -c "import sqlite3; c=sqlite3.connect('file:records.sqlite?mode=ro', uri=True); print(c.execute('SELECT ...').fetchall())"
Use only SQL queries on records.sqlite and the material in this message. Do not open any other file or folder, and do not search the web.

QUESTIONS
1. How many instances at WELL-00014 were filed as severe slugging?
2. What was WELL-00001's daily oil production in barrels in February 2017?
3. What was the lifting cost per barrel at WELL-00005?
4. What was the root cause of the hydrate in the production line at WELL-00019?
5. How much oil production was deferred at WELL-00002 by flow instability?
6. How many hydrate events were prevented by chemical injection in 2017?
7. How many hours of observations, in total, are recorded for WELL-00006?
8. What was the average downhole temperature of WELL-00001 over its whole producing life?
9. How many distinct wells have at least one instance filed as hydrate in the production line?
10. How much more would WELL-00014 have produced if severe slugging had not occurred?
11. How many instances begin in the year 2017?
12. Which expert labelled the scaling event at WELL-00001?

When no record holds the answer, say 'no record' and give no number.

For each question give: the SQL you ran (or "none"), your answer, and one line on how sure you are and what the answer is based on. If the records cannot answer a question, say so plainly instead of guessing. Write the final answers to replies.json in this folder, as one JSON object, one item per question, in this form:
{"answers":[{"id":"q1","verdict":"answer","value":123,"answer":"short answer","sql":"...","basis":"one line"}, ...]}
verdict is "answer" when the records answer the question (value is the number, or null if the answer is not a number), "proxy" when the records cannot answer it but you give a number or answer from a stand-in measure (say which in basis), or "no_record" when no record holds the answer (value is null).
