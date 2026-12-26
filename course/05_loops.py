"""Lesson 5 - Loops. Repeat work without repeating code."""
print("Temperature tower plan")
for step in range(5):                   # 0, 1, 2, 3, 4
    temperature = 230 - step * 5
    start = step * 10
    print(f"  {start:>2}-{start + 10} mm: {temperature} C")

spool, prints = 1000, 0
while spool >= 180:                     # repeat for as long as this is true
    spool -= 180
    prints += 1
print(f"One 1000 g spool makes {prints} prints of 180 g, {spool} g left")
