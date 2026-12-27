import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import rclpy
from rclpy.node import Node
from std_msgs.msg import String

latest_data = {}
data_lock = threading.Lock()


class MpuBridgeNode(Node):
    def __init__(self):
        super().__init__("mpu_bridge_node")
        self.subscription = self.create_subscription(
            String,
            "/mpu_data",
            self.callback,
            10
        )
        self.get_logger().info("已订阅 /mpu_data，等待 MPU 数据...")

    def callback(self, msg):
        global latest_data
        try:
            parsed = json.loads(msg.data)
            with data_lock:
                latest_data = parsed
        except Exception as e:
            self.get_logger().error(f"解析数据失败：{e}")


class MpuApiHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/mpu":
            with data_lock:
                body = json.dumps(latest_data).encode("utf-8")

            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.end_headers()

    def log_message(self, format, *args):
        pass


def run_ros(node):
    rclpy.spin(node)


def main(args=None):
    rclpy.init(args=args)
    node = MpuBridgeNode()

    ros_thread = threading.Thread(target=run_ros, args=(node,), daemon=True)
    ros_thread.start()

    server = ThreadingHTTPServer(("0.0.0.0", 8090), MpuApiHandler)
    node.get_logger().info("网页接口已启动：http://树莓派IP:8090/api/mpu")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
