# 树莓派 5 + ROS2 摄像头与 MPU6050 实时监测项目
`树莓派 5` `ROS2 Jazzy` `MPU6050` `USB Camera` `Python` `Three.js 3D` `HTTP / JSON`

## 项目简介
本项目基于树莓派与 ROS2，完成摄像头图像获取、MPU6050 真实姿态数据读取、数据中转以及网页可视化。网页可以同时展示视频画面、传感器数值和随姿态变化的 3D 模型。

项目区分两部分：在树莓派上实现的真实系统（真实摄像头链路、真实 MPU6050），以及用于展示逻辑的电脑离线版本。两者分开说明，不混为一谈。

## 一、项目演示视频

[https://github.com/user-attachments/assets/0a88a052-631d-47f0-b54d-67f2a0ebdc1](https://github.com/user-attachments/assets/75146606-02d0-451b-9e77-e30bcb29ec7b)

## 二、系统架构与数据流
【传感器链路】
MPU6050 ──I2C──> mpu_ros.py（ROS2节点）
│  /mpu_data（String，内容为JSON）
▼
mpu_web.py（订阅 + HTTP服务 :8090）
│  /api/mpu（JSON）
▼
网页：数据卡片 + Three.js 3D方块（Roll / Pitch）
【视频链路】
USB摄像头 ──> ROS（/image_raw）
│
▼
:8080 视频服务（stream?topic=/image_raw）
│
▼
网页展示
注：:8080 的视频转发程序需要单独配置。

## 三、MPU6050 开发流程

### 当前版本将功能拆分成两个程序：

- `mpu_ros_node.py`：直接读取 MPU6050，完成校准和姿态计算，将数据发布到 ROS 2 话题 `/mpu_data`。
- `ros_mpu_bridge.py`：订阅 `/mpu_data`，保存最新数据，并通过 `/api/mpu` 提供给网页。
- `index.html`：请求数据并显示，同时使用 Three.js 渲染 3D 模型。

数据流：

```text
MPU6050
   ↓ I²C
mpu_ros_node.py
   ↓ ROS 2 话题：/mpu_data
ros_mpu_bridge.py
   ↓ HTTP：/api/mpu
index.html
   ↓
数据展示 + Three.js 姿态模型
```

在这个版本中，ROS 2 负责在不同程序之间传递数据。采集节点不需要直接处理网页请求，桥接程序也不需要直接操作 MPU6050。这样的结构更加清晰，也为以后接入更多 ROS 节点打下基础，例如摄像头处理、机器人状态监测、SLAM 或导航。

目前 `/mpu_data` 使用的是 `std_msgs/String`，消息内容为 JSON，主要是为了快速对接网页。后续可以进一步改成更标准的 `sensor_msgs/Imu` 消息类型。

### 单程序架构版本

项目按照从底层数据到网页展示的顺序逐步开发，每完成一步并确认正常后，再进行下一步。

raw_test.py（查看原始数据）→ mpu_calib.py（计算陀螺仪零偏）→ yaw_debug.py（测试 Yaw）→ mpu_test.py（测试完整姿态）→ mpu_server.py（给网页提供数据）→ index.html（网页展示）。

1. **raw_test.py：查看原始数据**
   - 通过 I²C 读取 MPU6050 的加速度和陀螺仪数据。
   - 不计算姿态，主要用于确认通信是否正常，以及各个轴的数据是否合理。
   - 如果模块水平放置，加速度数据应大致满足 az ≈ 1g，ax、ay 接近 0。

2. **mpu_calib.py：计算陀螺仪零偏**
   - 校准时保持 MPU6050 完全静止。
   - 在一段时间内连续读取陀螺仪数据，计算各轴数据的平均值，作为陀螺仪零偏。
   - 后续读取数据时减去零偏，以减少静止时的角度漂移。

3. **yaw_debug.py：测试 Yaw 角**
   - 在完成零偏补偿后，通过 yaw += gz × dt 计算 Yaw。
   - 主要用于观察模块静止时 Yaw 是否稳定，以及模块旋转时 Yaw 是否能够正常变化。
   - 当前 Yaw 属于相对角度，长时间运行仍可能出现漂移。

4. **mpu_test.py：测试完整姿态**
   - 通过加速度数据计算 Roll、Pitch。
   - 通过陀螺仪积分计算 Yaw。
   - 在终端持续输出三个姿态角，用于确认整体计算结果是否正常。

5. **mpu_server.py：提供网页数据接口**
   - 在后台持续读取 MPU6050 数据并计算姿态。
   - 将数据整理为 JSON，通过 /api/mpu 接口提供给网页。

6. **index.html：网页展示**
   - 显示 Roll、Pitch、Yaw、温度和加速度数据。
   - 使用 Three.js 根据姿态角更新方块的旋转状态。

### 程序目录

- `mpu_server.py`：正式主程序，放在仓库根目录。
- `tests/raw_test.py`：原始数据测试程序。
- `tests/mpu_calib.py`：陀螺仪零偏计算程序。
- `tests/yaw_debug.py`：Yaw 角测试程序。
- `tests/mpu_test.py`：完整姿态测试程序。
- `index.html`：网页文件。

### 项目文件

```text
raspberrypi-mpu6050-web/
├── README.md
├── index.html
├── src/
│   ├── mpu_ros_node.py
│   └── ros_mpu_bridge.py
├── mpu_server.py
└── tests/
    ├── raw_test.py
    ├── mpu_calib.py
    ├── yaw_debug.py
    └── mpu_test.py
```

文件说明：

- `index.html`：前端页面，负责显示数据和 3D 模型。
- `src/mpu_ros_node.py`：ROS 2 采集节点，读取 MPU6050 并发布数据。
- `src/ros_mpu_bridge.py`：ROS 2 桥接程序，订阅数据并提供网页接口。
- `mpu_server.py`：早期单程序版本，保留作为项目发展过程的记录。
- `tests/`：开发过程中使用的测试程序。

## 四、详细协议说明
| 层级 / 模块 | 具体内容 | 状态 |
| ---- | ---- | ---- |
| 摄像头接入（USB / UVC） | 摄像头通过 USB 接入，遵循 UVC 标准；图像封装为 ROS 的 sensor_msgs/Image，发布到 /image_raw。需要关注分辨率、帧率、编码、延迟。 | 链路确认，参数待验证 |
| MPU6050 ↔ 树莓派（I2C） | 使用 I2C1 通信，地址 0x68。读取 WHO_AM_I 校验设备；唤醒传感器，读取加速度、陀螺仪；16 位原始数据做有符号转换。 | 代码确认（接线待实测） |
| 数据换算与姿态计算 | 加速度 ±2g、陀螺仪 ±250°/s 标定换算；依靠加速度求解 Roll、Pitch。无法获取 Yaw，需要磁力计补充。 | 代码确认 |
| ROS2 Topic + DDS | 传感器数据发布为 String 类型 JSON；图像话题 /image_raw，由 DDS 完成节点通信。 | 代码确认 |
| 网页 ↔ mpu_web（HTTP + JSON） | 本地 HTTP 服务监听 8090，接口 /api/mpu 返回最新传感器数据；前端定时拉取更新 3D 姿态。 | 代码确认 |
| 视频流展示 | 网页读取 MJPEG 视频流，需要配套视频转发服务。 | 待确认 |
| 网络（Wi‑Fi） | 树莓派和电脑连同一个热点，局域网访问 8090、8080 端口。 | 部分确认 |
| 调试（SSH） | 无显示器，通过 SSH 远程登录树莓派调试。 | 已使用 |
| Three.js 前端 | 网页渲染 3D 方块，跟随传感器姿态旋转，页面自适应。 | 代码确认 |

优化方向：图像压缩、QoS 调参、降低延迟，后续可以尝试 WebRTC。

## 五、MPU6050 接线
MPU6050                 树莓派（BCM）
VCC  ─────────────── Pin 1  ｜3.3V
GND  ─────────────── Pin 6  ｜GND
SDA  ─────────────── Pin 3  ｜GPIO2 / SDA1
SCL  ─────────────── Pin 5  ｜GPIO3 / SCL1
AD0 / INT / XDA / XCL：本次实验暂不连接
默认地址：0x68（AD0 拉高则为 0x69）
- 树莓派系统内提前开启 I2C
- 校验命令：`sudo i2cdetect -y 1`，看到 68 代表识别成功
- 接线前断电，禁止直接接 5V，容易烧坏模块

## 六、电脑离线版
离线版本用来在电脑上模拟逻辑，不需要树莓派硬件：
- `pub_img.py`：电脑本机摄像头发布图像
- `web_bridge.py`：网页数据转发
- `sim_imu_pub.py`：模拟 IMU 姿态数据
