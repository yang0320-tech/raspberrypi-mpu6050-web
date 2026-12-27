import smbus2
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

    gx = signed((d[8] << 8) | d[9]) / 131.0
    gy = signed((d[10] << 8) | d[11]) / 131.0
    gz = signed((d[12] << 8) | d[13]) / 131.0

    return gx, gy, gz

print("保持 MPU 完全不动，开始校准，持续 5 秒...")
start = time.time()
count = 0
sum_gx = 0.0
sum_gy = 0.0
sum_gz = 0.0

while time.time() - start < 5.0:
    gx, gy, gz = read_raw()
    sum_gx += gx
    sum_gy += gy
    sum_gz += gz
    count += 1
    time.sleep(0.02)

bias_gx = sum_gx / count
bias_gy = sum_gy / count
bias_gz = sum_gz / count

print("校准完成：")
print(f"bias_gx = {bias_gx:.6f}")
print(f"bias_gy = {bias_gy:.6f}")
print(f"bias_gz = {bias_gz:.6f}")
print("把这三个值填到程序里，就可以减少陀螺仪零偏。")
