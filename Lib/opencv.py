# openCV tracing module

import cv2
import numpy as np
import config as c


def trace(frame):
    height, width = frame.shape[:2]

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    # 抓取顏色範圍 可用testHSV來測量
    lower_white = np.array(c.LOWER_WHITE)
    upper_white = np.array(c.UPPER_WHITE)
    mask = cv2.inRange(hsv, lower_white, upper_white)
    mask = cv2.dilate(mask, None, iterations=2)  # 膨脹
    mask = cv2.erode(mask, None, iterations=2)  # 侵蝕
    mask = cv2.erode(mask, None, iterations=2)  # 侵蝕
    mask = cv2.dilate(mask, None, iterations=2)  # 膨脹

    # 找出白線輪廓
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    min_area = 500
    max_area = 50000
    triangle = 0
    for contour in contours:
        # 忽略過大或過小的輪廓
        if cv2.contourArea(contour) < min_area or cv2.contourArea(contour) > max_area:
            continue

        # 近似輪廓
        peri = cv2.arcLength(contour, True)
        approx = cv2.approxPolyDP(contour, 0.04 * peri, True)

        # 判斷三角形終點位置
        if len(approx) == 3:
            cv2.drawContours(frame, [approx], -1, (0, 255, 0), 2)
            x, y = approx[0][0]
            cv2.putText(
                frame,
                "triangle",
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                2,
            )
            triangle = 1

    color = mask[height // 4]  # 看 height//4 的像素
    white_count = np.sum(color > 200)  # 計算白色像素點的數量
    white_index = np.where(color > 200)  # 找出白色像素點的索引位置
    if white_count == 0:  # 防止white_count=0
        return frame, 0, triangle

    center = (
        white_index[0][white_count - 1] + white_index[0][0]
    ) / 2  # 計算出白色像素點的中心位置
    half_width = width // 2
    direction = center - half_width  # 計算出中心位置與畫面中心的距離

    # 畫出中心線和方向線
    cv2.line(frame, (half_width, 30), (half_width, 90), (0, 255, 0), 1, 4)
    cv2.line(
        frame,
        (width // 4, height // 4),
        (width // 4 * 3, height // 4),
        (0, 255, 0),
        1,
        4,
    )
    cv2.line(frame, (int(center), 40), (int(center), 80), (0, 0, 255), 1, 4)
    # 在畫面上顯示方向值
    cv2.putText(
        frame,
        "distance:%s" % direction,
        (int(center) - 40, 220),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (0, 255, 255),
        2,
    )

    return frame, direction, triangle


if __name__ == "__main__":
    pass
