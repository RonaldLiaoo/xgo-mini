# XGO-mini UART communication library

import serial
import config as c

xgo = serial.Serial(  # 機器狗通訊格式
    port=c.SERIAL_PORT,
    baudrate=c.SERIAL_BAUDRATE,
    parity=serial.PARITY_NONE,
    stopbits=serial.STOPBITS_ONE,
    bytesize=serial.EIGHTBITS,
    timeout=1,
)
prefix = [0x55, 0x00]  # 字頭
suffix = [0x00, 0xAA]  # 字尾


def move_x(speed):  # 前進速度
    length = [0x09]  # 長度
    row = [0x00]  # 指令類型:寫
    command = [0x30, speed]  # 指令地址、數據
    checksum = [255 - sum(length + row + command) % 256]  # 校驗和

    data = prefix + length + row + command + checksum + suffix  # 指令寫成數據
    send = bytes(data)  # 轉二進制
    xgo.write(send)  # 通訊輸出


def move_y(speed):  # 左右移動
    length = [0x09]  # 長度
    row = [0x00]  # 指令類型:寫
    command = [0x31, speed]  # 指令地址、數據
    checksum = [255 - sum(length + row + command) % 256]  # 校驗和

    data = prefix + length + row + command + checksum + suffix  # 指令寫成數據
    send = bytes(data)  # 轉二進制
    xgo.write(send)  # 通訊輸出


def turn(rev):  # 轉身
    length = [0x09]  # 長度
    row = [0x00]  # 指令類型:寫
    command = [0x32, rev]  # 指令地址、數據
    checksum = [255 - sum(length + row + command) % 256]  # 校驗和

    data = prefix + length + row + command + checksum + suffix  # 指令寫成數據
    send = bytes(data)  # 轉二進制
    xgo.write(send)  # 通訊輸出


def action(a):  # 動作指令
    length = [0x09]  # 長度
    row = [0x00]  # 指令類型:寫
    command = [0x3E, a]  # 指令地址、數據
    checksum = [255 - sum(length + row + command) % 256]  # 校驗和

    data = prefix + length + row + command + checksum + suffix  # 指令寫成數據
    send = bytes(data)  # 轉二進制
    xgo.write(send)  # 通訊輸出


def control(address, a):  # 寫入控制 address需以十進制輸入
    length = [0x09]  # 長度
    row = [0x00]  # 指令類型:寫
    command = [address, a]  # 指令地址、數據
    checksum = [255 - sum(length + row + command) % 256]  # 校驗和

    data = prefix + length + row + command + checksum + suffix  # 指令寫成數據
    send = bytes(data)  # 轉二進制
    xgo.write(send)  # 通訊輸出


def IMU_write(a):  # 自穩定模式 寫入
    length = [0x09]  # 長度
    row = [0x00]  # 指令類型:寫
    command = [0x61, a]  # 指令地址、數據
    checksum = [255 - sum(length + row + command) % 256]  # 校驗和

    data = prefix + length + row + command + checksum + suffix  # 指令寫成數據
    send = bytes(data)  # 轉二進制
    xgo.write(send)  # 通訊輸出


# def IMU_read(a): #自穩定模式 讀取
#     length = [0x09] #長度
#     row = [0x02] #指令類型:讀
#     command = [0x61, a] #指令地址、數據
#     checksum = [255 - sum(length + row + command) % 256] #校驗和

#     data = prefix + length + row + command + checksum + suffix #指令寫成數據
#     send = bytes(data) #轉二進制
#     #資料讀取
