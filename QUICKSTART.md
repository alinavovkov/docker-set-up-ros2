# Quick Start Guide - Швидкий старт

## На локальному ПК (Mac/Windows/Linux)

### 1️⃣ Збірка образу
```bash
cd ~/robot-docker
docker build -t robot-ros2:latest .
```

### 2️⃣ Перевірка ROS 2
```bash
docker run --rm --network=host robot-ros2:latest \
  bash -c "source /opt/ros/jazzy/setup.bash && echo \$ROS_DISTRO"
# Очікуваний результат: jazzy
```

### 3️⃣ Перевірка пакетів
```bash
docker run --rm --network=host robot-ros2:latest \
  bash -c "source /opt/ros/jazzy/setup.bash && \
           source /ros2_ws/install/setup.bash && \
           ros2 pkg list | grep -E 'diff_drive|camera'"
# Очікуваний результат: camera_driver та diff_drive_l298n
```

### 4️⃣ Запуск bash всередину контейнера
```bash
docker run -it --rm --network=host robot-ros2:latest bash

# Всередину контейнера:
source /opt/ros/jazzy/setup.bash
source /ros2_ws/install/setup.bash

# Список доступних команд:
ros2 pkg list
ros2 run diff_drive_l298n motor_node  # Буде помилка GPIO - це нормально
ros2 topic list
```

---

## На Raspberry Pi 5

### 1️⃣ Завантажити образ

```bash
# Варіант A: прямо з реєстру (якщо доступно)
docker pull robot-ros2:latest

# Варіант B: з файлу (якщо передано tar.gz)
docker load < robot-ros2.tar.gz
```

### 2️⃣ Запустити систему

**Базовий запуск (без GPIO/камери):**
```bash
docker run -it --rm --network=host robot-ros2:latest bash
```

**Із GPIO та камерою (повна система):**
```bash
docker run -it --rm \
  --device /dev/gpiochip4 \
  --device /dev/video0 \
  --privileged \
  --network=host \
  robot-ros2:latest \
  bash
```

**Запустити вузли всередину контейнера:**
```bash
source /opt/ros/jazzy/setup.bash
source /ros2_ws/install/setup.bash

# Керування моторами
ros2 run diff_drive_l298n motor_node

# Камера (в іншому терміналі контейнера)
ros2 run camera_driver camera_node

# Або запустити launch
ros2 launch diff_drive_l298n robot_launch.py
```

### 3️⃣ Моніторинг з ПК

```bash
# На ПК
export ROS_DOMAIN_ID=0
export ROS_LOCALHOST_ONLY=0

ros2 topic list              # Список топіків
ros2 node list               # Список вузлів

# Відправити команду
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist \
  "{linear: {x: 0.1}, angular: {z: 0.5}}"

# Слухати відповіді
ros2 topic echo /odom
```

---

## Завдання для тестування

### На ПК (локально)
- [ ] Образ збудований без помилок
- [ ] ROS_DISTRO = jazzy
- [ ] Пакети знайдені (diff_drive_l298n, camera_driver)
- [ ] Можна запустити bash всередину контейнера
- [ ] ROS 2 топіки доступні (/cmd_vel, /odom)

### На Raspberry Pi 5
- [ ] Образ завантажено
- [ ] Контейнер запускається з GPIO та камерою
- [ ] motor_node запускається (GPIO буде активний)
- [ ] camera_node запускається (камера буде активна)
- [ ] З ПК можна публікувати команди на /cmd_vel
- [ ] З ПК можна слухати /odom

---

## Типові помилки та рішення

| Помилка | Рішення |
|---------|---------|
| `can't open gpiochip4` | На ПК це нормально. На Pi додайте `--device /dev/gpiochip4 --privileged` |
| `Image not found` | Збудуйте образ: `docker build -t robot-ros2:latest .` |
| `Cannot connect to /dev/video0` | Камера не підключена. Додайте `--device /dev/video0` |
| `Permission denied` | Запустіть з `--privileged` |
| Вузли не бачать один одного | Встановіть `ROS_DOMAIN_ID=0` на обох машинах |

---

## Корисні команди

```bash
# Переглянути образи
docker images

# Видалити образ
docker rmi robot-ros2:latest

# Переглянути запущені контейнери
docker ps

# Зайти в запущений контейнер
docker exec -it <container_id> bash

# Логи контейнера
docker logs <container_id>

# Встановити в контейнер додатково (всередину)
apt-get update && apt-get install -y <package>

# Сохранити образ у файл
docker save robot-ros2:latest | gzip > robot-ros2.tar.gz

# Завантажити образ з файлу
docker load < robot-ros2.tar.gz
```

---


**Документація**:
- Детальна документація Dockerfile: `DOCKERFILE_DOCUMENTATION.md`
- Протокол тестування: `PROTOCOL_D_VERIFICATION.md`
- Результати етапу D: `STAGE_D_RESULTS.md`
- Повний README: `README.md`
