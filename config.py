# Global variables
distance = 0
left_direction_filtered = 0
right_direction_filtered = 0
line_filtered = 0

# Motor control values
MOVE_STOP = 128
MOVE_FORWARD = 255
MOVE_BACKWARD = 0
TURN_LEFT = 194
TURN_RIGHT = 62

# UART communication values
SERIAL_PORT = "/dev/ttyS0"
SERIAL_BAUDRATE = 115200

# Bluetooth communication values
BLUETOOTH_PORT = "/dev/rfcomm0"
BLUETOOTH_BAUDRATE = 9600
arrive = "1"
abstable = "2"
turn_right = "3"
turn_left = "4"
recv = "0"

# Ultrasound GPIO setup
TRIG = 23
ECHO = 24

# OpenCV parameters
# [色相, 飽和度, 亮度]，抓取上下界顏色範圍 可用testHSV來測量
LOWER_WHITE = [50, 0, 180]
UPPER_WHITE = [255, 50, 255]

# Sensor thresholds
DIST_THRESHOLD = 15
LINE_THRESHOLD = 50

# Move states
MOVE_STAGE1 = 35
MOVE_STAGE2 = 25
