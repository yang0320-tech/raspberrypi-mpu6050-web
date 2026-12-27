import smbus2
import math
import time

bus = smbus2.SMBus(1)
addr = 0x68
bus.write_byte_data(addr, 0x6B, 0)
time.sleep(0.1)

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

print("校准 3 秒，不要动 MPU...")
start = time.time()
count = 0
sum_gx = 0.0
sum_gy = 0.0
sum_gz = 0.0

while time.time() - start < 3.0:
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

    print(f"Roll: {roll:.2f}  Pitch: {pitch:.2f}  Yaw: {yaw:.2f}")
    time.sleep(0.1)
