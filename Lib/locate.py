# Function to locate the xgomini at the end of the path

import time
import config as c
from xgolib import move_x, move_y, turn


def locate(speed, Stop, triangle):
    count = 0

    move_x(c.MOVE_STOP)
    move_y(c.MOVE_STOP)
    turn(c.MOVE_STOP)
    time.sleep(1.5)
    while not Stop.is_set():
        if (triangle == 0) and (count <= 2):
            turn(c.TURN_RIGHT)
            time.sleep(0.8)
            turn(c.MOVE_STOP)
            time.sleep(0.8)
            count += 1
        elif (triangle == 0) and (count == 3):
            turn(c.TURN_LEFT)
            time.sleep(2)
            turn(c.MOVE_STOP)
            time.sleep(0.8)
            count += 1
        elif (triangle == 0) and (count <= 5):
            turn(c.TURN_LEFT)
            time.sleep(0.8)
            turn(c.MOVE_STOP)
            time.sleep(0.8)
            count += 1
        elif (triangle == 0) and (count > 5):
            turn(c.TURN_RIGHT)
            time.sleep(1.2)
            turn(c.MOVE_STOP)
            time.sleep(0.8)
            move_x(speed)
            time.sleep(5)
            move_x(c.MOVE_STOP)
            Stop.set()
        elif triangle == 1:
            move_x(speed)
            time.sleep(5)
            move_x(c.MOVE_STOP)
            Stop.set()
