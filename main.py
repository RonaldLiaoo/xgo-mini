import serial
import cv2
import threading
import time
import RPi.GPIO as GPIO

import config as c
from Lib.xgolib import move_x, move_y, turn
from Lib.filter import MAfilter
from Lib.opencv import trace
from Lib.locate import locate

# UART communication settings
xgo = serial.Serial(
    port=c.SERIAL_PORT,
    baudrate=c.SERIAL_BAUDRATE,
    parity=serial.PARITY_NONE,
    stopbits=serial.STOPBITS_ONE,
    bytesize=serial.EIGHTBITS,
    timeout=1,
)
prefix = [0x55, 0x00]  # header
suffix = [0x00, 0xAA]  # footer

# Bluetooth communication settings
bluetooth = serial.Serial(c.BLUETOOTH_PORT, c.BLUETOOTH_BAUDRATE)

# ultrasound GPIO setup
GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)
GPIO.setup(c.TRIG, GPIO.OUT)
GPIO.setup(c.ECHO, GPIO.IN)

# OpenCV camera setup
cap = cv2.VideoCapture(0, cv2.CAP_V4L2)
if not cap.isOpened():
    raise ValueError("無法讀取攝像頭圖片")
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)

# Thread control flags
Stop = threading.Event()
Turn_left = threading.Event()
Turn_right = threading.Event()
Turn_done = threading.Event()
Locate_start = threading.Event()


# Function to get distance from ultrasonic sensor
def get_distance():
    global distance
    while not Stop.is_set():
        GPIO.output(c.TRIG, GPIO.HIGH)
        time.sleep(0.3)
        GPIO.output(c.TRIG, GPIO.LOW)
        while GPIO.input(c.ECHO) == 0:
            start = time.time()
        while GPIO.input(c.ECHO) == 1:
            end = time.time()
        distance = (end - start) * 17150


# Function to move the robot based on sensor readings
def move_sensor(speed):
    dodge = 0
    check = 0
    check_left = 0
    check_right = 0
    sensor_value = [0, 0, 0]
    filtered_signal = 30
    record = 1
    window_size = 3
    global move
    global distance
    global left_direction_filtered
    global right_direction_filtered
    global line_filtered
    try:
        while not (Stop.is_set() or Locate_start.is_set()):
            if Turn_left.is_set():
                move_x(c.MOVE_STOP)
                move_y(c.MOVE_STOP)
                # bluetooth.write(c.turn_left.encode("utf-8"))
                time.sleep(0.5)

                turn(c.TURN_LEFT)
                time.sleep(2)

                turn(c.MOVE_STOP)
                Turn_done.set()
                time.sleep(0.5)
                continue
            if Turn_right.is_set():
                move_x(c.MOVE_STOP)
                move_y(c.MOVE_STOP)
                # bluetooth.write(c.turn_right.encode("utf-8"))
                time.sleep(0.5)

                turn(c.TURN_RIGHT)
                time.sleep(2)

                turn(c.MOVE_STOP)
                Turn_done.set()
                time.sleep(0.5)
                continue

            time.sleep(0.3)

            if record == 1:
                sensor_value[record - 1] = distance
                filtered_signal = sensor_value[record - 1]
                record += 1
            elif record == 2:
                sensor_value[record - 1] = distance
                filtered_signal = (
                    sensor_value[record - 1] + sensor_value[record - 2]
                ) / 2
                record += 1
            elif record >= 3:
                sensor_value[0] = sensor_value[1]
                sensor_value[1] = sensor_value[2]
                sensor_value[2] = distance
                filtered_signal = MAfilter(sensor_value, window_size)
                record = 3

            if (filtered_signal < c.DIST_THRESHOLD) & (check < 1):
                move_x(c.MOVE_STOP)
                move_y(c.MOVE_STOP)
                turn(c.MOVE_STOP)
                check += 1
            elif (filtered_signal < c.DIST_THRESHOLD) & (check >= 1):
                move_x(c.MOVE_STOP - 3)
                move_y(speed + 10)
                turn(c.MOVE_STOP)
                dodge = 11
                check = 1
                # bluetooth.write(c.abstable.encode("utf-8"))
            elif dodge > 0:
                move_x(c.MOVE_STOP - 3)
                move_y(speed + 10)
                turn(c.MOVE_STOP)
                dodge += -1
                check = 0
            elif (line_filtered > c.LINE_THRESHOLD) & (check_right < 1):
                move_x(c.MOVE_STOP)
                move_y(c.MOVE_STOP)
                turn(c.MOVE_STOP)
                check_right += 1
            elif (line_filtered > c.LINE_THRESHOLD) & (check_right >= 1):
                move_x(c.MOVE_STOP - 3)
                move_y(speed + 10)
                turn(c.MOVE_STOP)
                check_right = 1
            elif (line_filtered < -c.LINE_THRESHOLD) & (check_left < 1):
                move_x(c.MOVE_STOP)
                move_y(c.MOVE_STOP)
                turn(c.MOVE_STOP)
                check_left += 1
            elif (line_filtered < -c.LINE_THRESHOLD) & (check_left >= 1):
                move_x(c.MOVE_STOP - 3)
                move_y(c.MOVE_FORWARD - speed - 10)
                turn(c.MOVE_STOP)
                check_left = 1
            else:
                move_x(speed)
                move_y(c.MOVE_STOP)
                turn(c.MOVE_STOP)
                dodge = 0
                check = 0
                check_right = 0
                check_left = 0
                move += 1

    except KeyboardInterrupt:
        move_x(c.MOVE_STOP)
        move_y(c.MOVE_STOP)
        turn(c.MOVE_STOP)


# Function to handle OpenCV processing
def opencv():
    frame_skip = 3
    frame_count = 0
    record = 1
    line_value = [0, 0, 0]
    global line_filtered
    global triangle

    while not Stop.is_set():
        ret, frame = cap.read()
        if not ret:
            print("Error: 無法讀取影像")
            break

        frame_count += 1
        if frame_count % frame_skip != 0:
            continue

        line_processed, line_direction, triangle = trace(frame)
        window_size = 3

        # recode line value
        if record == 1:
            line_value[record - 1] = line_direction
            line_filtered = line_value[record - 1]
            record += 1
        elif record == 2:
            line_value[record - 1] = line_direction
            line_filtered = (line_value[record - 1] + line_value[record - 2]) / 2
            record += 1
        elif record >= 3:
            line_value[0] = line_value[1]
            line_value[1] = line_value[2]
            line_value[2] = line_direction
            line_filtered = MAfilter(line_value, window_size)
            record = 3

        if line_processed is not None:
            cv2.imshow("Line Processed", line_processed)
            print("{}{:.1f}".format("Line: ", line_filtered))
            print()
        else:
            print("Error: Invalid processed image.")

        # Check for user input to exit
        if cv2.waitKey(1) & 0xFF == ord("q"):
            Stop.set()


# Function to start the xgomini
def xgo():
    print("Speed Range: 0-255")
    print("255 is the maximum forward speed, 0 is the maximum backward speed")
    speed = int(input("speed: "))

    global move
    global triangle
    move = 0

    Move = threading.Thread(target=move_sensor, args=(speed,))
    Move.daemon = True
    Opencv = threading.Thread(target=opencv)
    Opencv.daemon = True
    Ultrasound = threading.Thread(target=get_distance)
    Ultrasound.daemon = True
    Locate = threading.Thread(target=locate, args=(speed, Stop, triangle))
    Locate.daemon = True

    Opencv.start()
    Ultrasound.start()
    Move.start()

    while move < c.MOVE_STAGE1:
        print(move)
        time.sleep(0.1)

    Turn_left.set()
    Turn_done.wait()
    move = 0
    Turn_done.clear()
    Turn_left.clear()

    while move < c.MOVE_STAGE2:
        print(move)
        time.sleep(0.1)

    Locate_start.set()
    Move.join()
    Locate.start()

    # bluetooth.write(c.arrive.encode("utf-8"))

    Stop.wait()
    Opencv.join()
    Ultrasound.join()
    Locate.join()

    # END
    move_x(c.MOVE_STOP)
    move_y(c.MOVE_STOP)
    turn(c.MOVE_STOP)
    cap.release()
    cv2.destroyAllWindows()


def main():
    XGO = threading.Thread(target=xgo)  # XGO thread
    XGO.daemon = True
    XGO.start()

    Stop.wait()
    XGO.join()


if __name__ == "__main__":
    main()
