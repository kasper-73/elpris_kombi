from datetime import time

PERIODER = [
    (time(0, 0), time(6, 0), "lav"),
    (time(6, 0), time(17, 0), "høj"),
    (time(17, 0), time(21, 0), "spids"),
    (time(21, 0), time(23, 59, 59), "høj"),
]
