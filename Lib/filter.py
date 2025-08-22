# Function to apply a moving average filter to a signal


def MAfilter(signal, window_size):
    filtered_signal = []
    for i in range(len(signal)):
        start = max(0, i - window_size + 1)
        end = i + 1
        window = signal[start:end]
        filtered_signal.append(sum(window) / len(window))
    return filtered_signal[len(signal) - 1]


if __name__ == "__main__":
    # 原始訊號
    signal = [10, 30, 10, 10, 30, 10, 20]
    # 使用移動平均濾波器處理訊號
    window_size = 3  # 設定移動平均窗口大小
    filtered_signal = MAfilter(signal, window_size)
    print("signal:", signal)
    print("filtered_signal:{:.1f}".format(filtered_signal))
