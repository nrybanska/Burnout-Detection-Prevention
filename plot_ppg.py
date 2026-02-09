import serial
import matplotlib.pyplot as plt
from collections import deque

PORT = "/dev/cu.usbserial-0001"
BAUD = 115200

ser = serial.Serial(PORT, BAUD)

BUFFER_SIZE = 300  # ~6 seconds at 50 Hz (buffer of 300 samples)
data = deque([0]*BUFFER_SIZE, maxlen=BUFFER_SIZE)

plt.ion()
fig, ax = plt.subplots()
line, = ax.plot(data)
ax.set_title("Live PPG (IR signal)")
ax.set_xlabel("Samples")
ax.set_ylabel("IR value")

while True:
    try:
        line_data = ser.readline().decode().strip()
        if line_data.isdigit():
            data.append(int(line_data))
            line.set_ydata(data)
            line.set_xdata(range(len(data)))
            ax.relim()
            ax.autoscale_view()
            plt.pause(0.001)
    except KeyboardInterrupt:
        break
