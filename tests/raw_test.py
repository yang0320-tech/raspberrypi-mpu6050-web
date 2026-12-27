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

    ax = signed((d[0] << 8) | d[1]) / 16384.0
    ay = signed((d[2] << 8) | d[3]) / 16384.0
    az = signed((d[4] << 8) | d[5]) / 16384.0

    gx = signed((d[8] << 8) | d[9]) / 131.0
    gy = signed((d[10] << 8) | d[11]) / 131.0
    gz = signed((d[12] << 8) | d[13]) / 131.0

    return ax, ay, az, gx, gy, gz

while True:
    ax, ay, az, gx, gy, gz = read_raw()
    print(
        f"ax: {ax:.3f}  ay: {ay:.3f}  az: {az:.3f} | "
        f"gx: {gx:.3f}  gy: {gy:.3f}  gz: {gz:.3f}"
    )
    time.sleep(0.1)
