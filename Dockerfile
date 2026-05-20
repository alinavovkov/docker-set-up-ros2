# Базовий образ ROS 2 Jazzy
FROM ros:jazzy-ros-base
# Змінні середовища
ENV DEBIAN_FRONTEND=noninteractive
ENV ROS_DOMAIN_ID=0
# Встановлення системних залежностей
RUN apt-get update && apt-get install -y \
python3-pip \
python3-colcon-common-extensions \
python3-rosdep \
python3-opencv \
ros-jazzy-cv-bridge \
ros-jazzy-sensor-msgs \
ros-jazzy-geometry-msgs \
ros-jazzy-nav-msgs \
ros-jazzy-launch-ros \
v4l-utils \
&& rm -rf /var/lib/apt/lists/*
# Встановлення lgpio для GPIO (Raspberry Pi 5)
RUN pip3 install --break-system-packages lgpio pyyaml
# Створення робочого простору
WORKDIR /ros2_ws
# Копіювання вихідного коду
COPY ros2_ws/src /ros2_ws/src
# Збірка робочого простору
RUN /bin/bash -c 'source /opt/ros/jazzy/setup.bash && \
colcon build --symlink-install'
# Скрипт ініціалізації
RUN echo "#!/bin/bash" > /ros2_ws/entrypoint.sh && \
echo "source /opt/ros/jazzy/setup.bash" >> /ros2_ws/entrypoint.sh && \
echo "source /ros2_ws/install/setup.bash" >> /ros2_ws/entrypoint.sh && \
echo 'exec "$@"' >> /ros2_ws/entrypoint.sh && \
chmod +x /ros2_ws/entrypoint.sh
ENTRYPOINT ["/ros2_ws/entrypoint.sh"]
CMD ["bash"]