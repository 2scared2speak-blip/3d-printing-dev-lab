# Create a printable model

Write a Python script in the style of projects/p06_storage_tray.py that makes <part>.
Outer size: <L x W x H mm>. It must fit <measured thing, size, tolerance>.
Printer: Creality K2, 0.4 mm nozzle, 260 x 260 x 260 mm. Material: <PLA/PETG/...>.
Limits: walls at least 1.2 mm, overhangs up to 45 degrees, no support, flat side on z=0.
Every size is a named parameter. Refuse impossible sizes with a clear message.
Add tests: closed surface, one piece, outer size, volume between two sensible limits.
Tell me the print direction and why.
