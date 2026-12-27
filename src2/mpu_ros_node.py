import math
import time
import json
import smbus2
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

MPU_ADDR = 0x68
PWR_MGMT_1 = 0x6B
ACCEL_XOUT_H = 0x3B
GYRO_XOUT_H = 0x43
TEMP_OUT_H = 0x41


def read_word(bus, reg):
    high = bus.read_byte_data(MPU_ADDR, reg)
    low = bus.read_byte_data(MPU_ADDR, reg + 1)
    value = (high << 8) | low
    if value >= 0x8000:
        value -= 0x10000
    return value


class MpuRosNode(Node):
    def __init__(self):
        super().__init__("mpu_ros_node")

        self.bus = smbus2.SMBus(1)
        self.bus.write_byte_data(MPU_ADDR, PWR_MGMT_1, 0)
        time.sleep(0.1)

        self.get_logger().info("正在校准陀螺仪，请保持 MPU 完全不动...")
        gx_list = []
        gy_list = []
        gz_list = []

        for _ in range(100):
            gx_list.append(read_word(self.bus, GYRO_XOUT_H) / 131.0)
            gy_list.append(read_word(self.bus, GYRO_XOUT_H + 2) / 131.0)
            gz_list.append(read_word(self.bus, GYRO_XOUT_H + 4) / 131.0)
            time.sleep(0.02)

        self.bias_gx = sum(gx_list) / len(gx_list)
        self.bias_gy = sum(gy_list) / len(gy_list)
        self.bias_gz = sum(gz_list) / len(gz_list)
        self.get_logger().info(
            f"校准完成：{self.bias_gx:.3f}, {self.bias_gy:.3f}, {self.bias_gz:.3f}"
        )

        self.yaw = 0.0
        self.last_time = time.time()

        self.publisher = self.create_publisher(String, "/mpu_data", 10)
        self.timer = self.create_timer(0.05, self.publish_data)

    def publish_data(self):
        now = time.time()
        dt = now - self.last_time
        self.last_time = now

        ax = read_word(self.bus, ACCEL_XOUT_H) / 16384.0
        ay = read_word(self.bus, ACCEL_XOUT_H + 2) / 16384.0
        az = read_word(self.bus, ACCEL_XOUT_H + 4) / 16384.0

        gx = read_word(self.bus, GYRO_XOUT_H) / 131.0 - self.bias_gx
        gy = read_word(self.bus, GYRO_XOUT_H + 2) / 131.0 - self.bias_gy
        gz = read_word(self.bus, GYRO_XOUT_H + 4) / 131.0 - self.bias_gz

        temp_raw = read_word(self.bus, TEMP_OUT_H)
        temp_c = temp_raw / 340.0 + 36.53

        roll = math.degrees(math.atan2(ay, az))
        pitch = math.degrees(
            math.atan2(-ax, math.sqrt(ay * ay + az * az))
        )
        self.yaw += gz * dt

        data = {
            "ax": ax,
            "ay": ay,
            "az": az,
            "gx": gx,
            "gy": gy,
            "gz": gz,
            "roll": roll,
            "pitch": pitch,
            "yaw": self.yaw,
            "temp": temp_c,
        }

        msg = String()
        msg.data = json.dumps(data)
        self.publisher.publish(msg)
        self.get_logger().info(json.dumps(data), throttle_duration_sec=1.0)


def main(args=None):
    rclpy.init(args=args)
    node = MpuRosNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
