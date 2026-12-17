"""Computes S(100) once, saves it in answer.txt and reuses it on later runs.
Keep this file in the same folder as euler843.py."""
from time import perf_counter

start = perf_counter()
try:
    with open("answer.txt") as file:
        answer = int(file.read())
except (FileNotFoundError, ValueError):
    from euler843 import S
    answer = S(100)
    with open("answer.txt", "w") as file:
        file.write(str(answer))
elapsed = perf_counter() - start

print(answer)
try:
    with open("time.txt") as file:
        old_times = file.read()
except FileNotFoundError:
    old_times = ""
with open("time.txt", "w") as file:
    file.write(f"{elapsed:.6f} seconds (cached version)\n" + old_times)
