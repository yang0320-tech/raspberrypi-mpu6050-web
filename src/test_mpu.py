import smbus2
import time

bus = smbus2.SMBus(1)
addr = 0x68

# 唤醒 MPU6050
bus.write_byte_data(addr, 0x6B, 0)

def read_raw():
    data = bus.read_i2c_block_data(addr, 0x3B, 14)
    def combine(high, low):
        val = (high << 8) | low
        if val >= 0x8000:
            val -= 0x10000
        return val
    ax = combine(data[0], data[1])
    ay = combine(data[2], data[3])
    az = combine(data[4], data[5])
    gx = combine(data[8], data[9])
    gy = combine(data[10], data[11])
    gz = combine(data[12], data[13])
    return ax, ay, az, gx, gy, gz

if __name__ == "__main__":
    while True:
        a = read_raw()
        print(f"accel: {a[0:3]}, gyro: {a[3:]}")
        time.sleep(0.1)
