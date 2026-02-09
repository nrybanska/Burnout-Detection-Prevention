import serial
import matplotlib.pyplot as plt
from collections import deque
import numpy as np
from scipy.signal import find_peaks
import time

PORT = "/dev/cu.usbserial-0001"
BAUD = 115200
ser = serial.Serial(PORT, BAUD)

BUFFER_SIZE = 1500  # 1500 samples (around 30 seconds)
data = deque([0]*BUFFER_SIZE, maxlen=BUFFER_SIZE)

hrv_values = deque(maxlen=100)  # store last 100 HRV measurements
hrv_times = deque(maxlen=100)

HRV_INTERVAL = 5  
FS = 50  # sampling rate [Hz]
last_hrv_time = time.time()
start_time = time.time()

plt.ion()
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8,6))

line_ppg, = ax1.plot(data)
ax1.set_title("Live PPG (IR signal)")
ax1.set_ylabel("IR value")

line_hrv, = ax2.plot(hrv_times, hrv_values, 'r-o')
ax2.set_title("HRV over time")
ax2.set_ylabel("HRV [ms]")
ax2.set_xlabel("Time [s]")

while True:
    try:
        line_data = ser.readline().decode().strip()
        if line_data.isdigit():
            data.append(int(line_data))

            # update PPG plot
            line_ppg.set_ydata(data)
            line_ppg.set_xdata(range(len(data)))
            ax1.relim()
            ax1.autoscale_view()

        # compute HRV every HRV_INTERVAL seconds
        if time.time() - last_hrv_time > HRV_INTERVAL:
            signal = np.array(data)
            peaks, _ = find_peaks(signal, distance=int(0.5*FS), prominence=500)

            if len(peaks) > 3:
                peak_times = peaks / FS
                ibi = np.diff(peak_times) * 1000  # convert to ms
                ibi = ibi[(ibi > 300) & (ibi < 2000)]
                if len(ibi) > 2:
                    rmssd = np.sqrt(np.mean(np.diff(ibi)**2))
                    bpm = 60000 / np.mean(ibi)
                    current_time = time.time() - start_time

                    hrv_values.append(rmssd)
                    hrv_times.append(current_time)

                    # update HRV plot
                    line_hrv.set_xdata(hrv_times)
                    line_hrv.set_ydata(hrv_values)
                    ax2.relim()
                    ax2.autoscale_view()

                    print(f"BPM: {bpm:.1f} | RMSSD: {rmssd:.1f} ms")

            last_hrv_time = time.time()

        plt.pause(0.001)

    except KeyboardInterrupt:
        break
