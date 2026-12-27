import smbus2
import math
import time
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

bus = smbus2.SMBus(1)
addr = 0x68
bus.write_byte_data(addr, 0x6B, 0)
time.sleep(0.1)

latest = {
    "roll": 0.0,
    "pitch": 0.0,
    "yaw": 0.0,
    "temp": 0.0,
    "ax": 0.0,
    "ay": 0.0,
    "az": 0.0,
    "time": 0.0
}
lock = threading.Lock()

def signed(v):
    if v >= 0x8000:
        v -= 0x10000
    return v

def read_raw():
    d = bus.read_i2c_block_data(addr, 0x3B, 14)

    ax = signed((d[0] << 8) | d[1]) / 16384.0
    ay = signed((d[2] << 8) | d[3]) / 16384.0
    az = signed((d[4] << 8) | d[5]) / 16384.0

    temp_raw = signed((d[6] << 8) | d[7])

    gx = signed((d[8] << 8) | d[9]) / 131.0
    gy = signed((d[10] << 8) | d[11]) / 131.0
    gz = signed((d[12] << 8) | d[13]) / 131.0

    return ax, ay, az, temp_raw, gx, gy, gz

print("正在校准，请保持 MPU 完全不动，持续 3 秒...")
calib_time = 3.0
start = time.time()
count = 0
sum_gx = 0.0
sum_gy = 0.0
sum_gz = 0.0

while time.time() - start < calib_time:
    ax, ay, az, temp_raw, gx, gy, gz = read_raw()
    sum_gx += gx
    sum_gy += gy
    sum_gz += gz
    count += 1
    time.sleep(0.02)

bias_gx = sum_gx / count
bias_gy = sum_gy / count
bias_gz = sum_gz / count
print(f"校准完成：gx={bias_gx:.3f}, gy={bias_gy:.3f}, gz={bias_gz:.3f}")

yaw = 0.0
last_time = time.time()

def update_data():
    global yaw, last_time, latest

    while True:
        now = time.time()
        dt = now - last_time
        last_time = now

        if dt > 0.2:
            dt = 0.1

        ax, ay, az, temp_raw, gx, gy, gz = read_raw()

        gx -= bias_gx
        gy -= bias_gy
        gz -= bias_gz

        roll = math.degrees(math.atan2(ay, az))
        pitch = math.degrees(math.atan2(-ax, math.sqrt(ay * ay + az * az)))

        yaw += gz * dt

        if yaw > 180:
            yaw -= 360
        elif yaw < -180:
            yaw += 360

        temp_c = temp_raw / 340.0 + 36.53

        data = {
            "roll": round(roll, 2),
            "pitch": round(pitch, 2),
            "yaw": round(yaw, 2),
            "temp": round(temp_c, 2),
            "ax": round(ax, 3),
            "ay": round(ay, 3),
            "az": round(az, 3),
            "time": now
        }

        with lock:
            latest = data

        time.sleep(0.1)

thread = threading.Thread(target=update_data, daemon=True)
thread.start()

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/mpu":
            with lock:
                content = json.dumps(latest, ensure_ascii=False).encode("utf-8")

            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(content)
        else:
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write("MPU server is running".encode("utf-8"))

    def log_message(self, format, *args):
        pass

print("服务已经启动：http://0.0.0.0:8090")
ThreadingHTTPServer(("0.0.0.0", 8090), Handler).serve_forever()
