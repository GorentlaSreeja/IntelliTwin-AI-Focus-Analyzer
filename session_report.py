import time
import csv

start = time.time()

input("Press ENTER to end study session...")

end = time.time()
duration = int(end - start)

with open("session_report.csv", "a", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["Session", duration])

print("Session saved!")
