import asyncio
import websockets
import json
import smbus2

bus = smbus2.SMBus(1)
addr = 0x68
bus.write_byte_data(addr, 0x6B, 0)

async def send_imu(websocket):
    while True:
        data = bus.read_i2c_block_data(addr, 0x3B, 14)
        def combine(h, l):
            v = (h << 8) | l
            if v >= 0x8000:
                v -= 0x10000
            return v
        ax = combine(data[0], data[1]) / 16384.0
        ay = combine(data[2], data[3]) / 16384.0
        az = combine(data[4], data[5]) / 16384.0
        gx = combine(data[8], data[9]) / 131.0
        gy = combine(data[10], data[11]) / 131.0
        gz = combine(data[12], data[13]) / 131.0
        await websocket.send(json.dumps({
            "ax": ax, "ay": ay, "az": az,
            "gx": gx, "gy": gy, "gz": gz
        }))
        await asyncio.sleep(0.1)

async def main():
    async with websockets.serve(send_imu, "0.0.0.0", 8765):
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
