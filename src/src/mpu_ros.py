import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
import smbus2
import time

class MPU6050Node(Node):
    def __init__(self):
        super().__init__("mpu6050_node")
        self.pub = self.create_publisher(Imu, "/imu", 10)
        self.timer = self.create_timer(0.1, self.cb)
        self.bus = smbus2.SMBus(1)
        self.addr = 0x68
        self.bus.write_byte_data(self.addr, 0x6B, 0)

    def read_raw(self):
        data = self.bus.read_i2c_block_data(self.addr, 0x3B, 14)
        def combine(high, low):
            val = (high << 8) | low
            if val >= 0x8000:
                val -= 0x10000
            return val
        ax = combine(data[0], data[1]) / 16384.0 * 9.8
        ay = combine(data[2], data[3]) / 16384.0 * 9.8
        az = combine(data[4], data[5]) / 16384.0 * 9.8
        gx = combine(data[8], data[9]) / 131.0 * 0.01745
        gy = combine(data[10], data[11]) / 131.0 * 0.01745
        gz = combine(data[12], data[13]) / 131.0 * 0.01745
        return ax, ay, az, gx, gy, gz

    def cb(self):
        ax, ay, az, gx, gy, gz = self.read_raw()
        msg = Imu()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = "imu_link"
        msg.linear_acceleration.x = ax
        msg.linear_acceleration.y = ay
        msg.linear_acceleration.z = az
        msg.angular_velocity.x = gx
        msg.angular_velocity.y = gy
        msg.angular_velocity.z = gz
        self.pub.publish(msg)

def main():
    rclpy.init()
    n = MPU6050Node()
    try:
        rclpy.spin(n)
    finally:
        n.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()
