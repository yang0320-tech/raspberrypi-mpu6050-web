# 树莓派 MPU6050 + 摄像头 ROS2 项目
基于 ROS2 Jazzy，树莓派采集摄像头画面与 MPU‑6050 六轴传感器数据，网页实时可视化展示。

## 🔗 在线演示
**网页交互演示（视频 + 传感器姿态）：**
https://yang0320-tech.github.io/raspberrypi-mpu6050-web/

## ✨ 功能介绍
- 摄像头实时视频采集与推送
- MPU‑6050 读取加速度、陀螺仪
- 传感器数据通过 WebSocket 转发到前端
- 网页同步展示视频画面、IMU 数据、姿态
- 局域网内可在电脑、手机浏览器访问

## 🧾 硬件清单
| 设备 | 说明 |
| ---- | ---- |
| 树莓派 | 运行 ROS2 与采集程序 |
| MPU‑6050 | 六轴加速度陀螺仪传感器，I2C 通信 |
| USB 摄像头 | 视频采集 |
| 杜邦线 | 传感器接线 |

## 📌 项目链路
摄像头(USB) → 图像采集 → WebSocket → 网页视频展示
MPU‑6050(I2C) → Python 读取 → WebSocket → 网页姿态展示

## 📦 依赖安装
```bash
pip install smbus2 websockets opencv-python
