import time

from answer import answer
from retrieve import search

question = "What is a primary key?"

start = time.time()
search(question)
print("search seconds:", round(time.time() - start, 2))

start = time.time()
answer(question)
print("first answer seconds:", round(time.time() - start, 2))

start = time.time()
answer(question)
print("second answer seconds:", round(time.time() - start, 2))