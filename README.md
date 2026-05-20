# Robot ROS 2 Jazzy - Docker Deployment Guide

## Документація (що читати)

1. `00_START_HERE.md` — куди дивитися спочатку (індекс).
2. `QUICKSTART.md` — швидкі команди для запуску/перевірки.
3. `PROTOCOL_D_VERIFICATION.md` — протокол перевірки (етап D).

Додатково: `DOCKERFILE_DOCUMENTATION.md`, `STAGE_D_RESULTS.md`.

## Огляд проекту

Це повний Docker-проект для розгортування ROS 2 Jazzy робота на **Raspberry Pi 5** з підтримкою:
- 🤖 Керування двигунами через GPIO (L298N драйвер)
- 📷 Обробки зображень з камери (ArUco marker detection)
- ⌨️ Телеоперації з клавіатури
- 🗺️ Виконання попередньо запрограмованих маршрутів

## Структура проекту

```
robot-docker/
├── Dockerfile                          # Конфігурація Docker-образу
├── QUICKSTART.md                       # Детальна документація Dockerfile
├── PROTOCOL_D_VERIFICATION.md          # Протокол тестування локально
├── README.md                           # Цей файл
│
├── ros2_ws/                            # ROS 2 робочий простір
│   ├── src/
│   │   ├── diff_drive_l298n/          # Пакет керування моторами
│   │   │   ├── package.xml
│   │   │   ├── setup.py
│   │   │   ├── diff_drive_l298n/
│   │   │   │   ├── motor_node.py      # Управління мотором та GPS
│   │   │   │   ├── keyboard_teleop_node.py
│   │   │   │   └── route_executor.py
│   │   │   ├── launch/
│   │   │   │   └── robot_launch.py    # Launch-файл для запуску системи
│   │   │   └── routes/
│   │   │       └── route.yaml         # Приклад маршруту
│   │   │
│   │   └── camera_driver/              # Пакет камери
│   │       ├── package.xml
│   │       ├── setup.py
│   │       └── camera_driver/
│   │           └── camera_node.py     # ArUco детекція
│   │
│   ├── build/                          # Результати збірки colcon
│   ├── install/                        # Встановлені пакети
│   └── log/                            # Логи збірки
│
│
└── 
```

## Вимоги

### На локальному ПК
- Docker Desktop (Mac/Windows) або Docker Engine (Linux)
- ~5 GB вільного місця
- Docker image: `robot-ros2:latest` (608 MB)

### На Raspberry Pi 5
- Raspberry Pi 5 (4GB RAM мінімум, краще 8GB)
- Raspberry Pi OS 64-bit (Bookworm)
- Docker Engine
- GPIO підключений до L298N драйвера
- USB камера (V4L2 сумісна) - опціонально

## Встановлення та запуск

### 1. Збірка Docker-образу (на локальному ПК)

```bash
cd ~/robot-docker
docker build -t robot-ros2:latest .
```

**Тривалість**: ~7-10 хвилин  
**Розмір образу**: 608 MB

### 2. Запуск локальної перевірки (на ПК)

```bash
# Перевірка версії ROS 2
docker run --rm --network=host robot-ros2:latest bash -c \
  "source /opt/ros/jazzy/setup.bash && echo \$ROS_DISTRO"

# Перевірка пакетів
docker run --rm --network=host robot-ros2:latest bash -c \
  "source /opt/ros/jazzy/setup.bash && \
   source /ros2_ws/install/setup.bash && \
   ros2 pkg list | grep -E 'diff_drive|camera_driver'"

# Тестування комунікації
# Термінал 1:
docker run --rm --network=host robot-ros2:latest bash -c \
  "source /opt/ros/jazzy/setup.bash && \
   source /ros2_ws/install/setup.bash && \
   ros2 topic echo /cmd_vel"

# Термінал 2:
docker run --rm --network=host robot-ros2:latest bash -c \
  "source /opt/ros/jazzy/setup.bash && \
   source /ros2_ws/install/setup.bash && \
   ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist \
   '{linear: {x: 0.1}, angular: {z: 0.5}}'"
```

### 3. Розгортування на Raspberry Pi 5

#### 3.1 Передача образу на Pi

**Варіант А**: Загрузити безпосередньо (потребує інтернету на Pi)
```bash
# На Pi
docker pull <registry>/robot-ros2:latest
```

**Варіант Б**: Зберегти та передати файл
```bash
# На ПК
docker save robot-ros2:latest | gzip > robot-ros2.tar.gz
scp robot-ros2.tar.gz pi@<pi-ip>:/tmp/

# На Pi
docker load < /tmp/robot-ros2.tar.gz
```

#### 3.2 Запуск на Pi (базовий)

```bash
# Інтерактивна сесія bash
docker run -it --rm --network=host robot-ros2:latest bash
```

#### 3.3 Запуск вузлів на Pi

**Керування моторами** (потребує GPIO):
```bash
docker run -it --rm \
  --device /dev/gpiochip4 \
  --privileged \
  --network=host \
  robot-ros2:latest \
  ros2 run diff_drive_l298n motor_node
```

**Обробка камери** (потребує /dev/video0):
```bash
docker run -it --rm \
  --device /dev/video0 \
  --network=host \
  robot-ros2:latest \
  ros2 run camera_driver camera_node
```

**Повна система** (launch-файл):
```bash
docker run -it --rm \
  --device /dev/gpiochip4 \
  --device /dev/video0 \
  --privileged \
  --network=host \
  robot-ros2:latest \
  ros2 launch diff_drive_l298n robot_launch.py
```

### 4. Моніторинг з ПК

```bash
# На ПК: налаштування для підключення до Pi
export ROS_DOMAIN_ID=0
export ROS_LOCALHOST_ONLY=0  # Для мережевої комунікації

# Перегляд доступних топіків
ros2 topic list

# Перегляд доступних вузлів
ros2 node list

# Відправка команди на робота
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist \
  '{linear: {x: 0.1}, angular: {z: 0.5}}'
```

## Налаштування

### GPIO Mapping (L298N Motor Driver)

```
Raspberry Pi 5 GPIO:
├── GPIO 17 (ENA)   ← Motor A PWM
├── GPIO 27 (IN1)   ← Motor A Direction 1
├── GPIO 22 (IN2)   ← Motor A Direction 2
├── GPIO 13 (ENB)   ← Motor B PWM
├── GPIO 26 (IN3)   ← Motor B Direction 1
└── GPIO 19 (IN4)   ← Motor B Direction 2
```

*Див. `motor_node.py` для налаштування пінів*

### Маршрут (route.yaml)

Приклад структури:
```yaml
steps:
  - linear: [0.1, 0.0, 0.0]    # [x, y, z] м/с
    angular: [0.0, 0.0, 0.0]   # [x, y, z] рад/с
    time: 5.0                   # Тривалість у секундах

  - linear: [0.0, 0.0, 0.0]
    angular: [0.0, 0.0, 0.5]   # Обертання
    time: 3.0
```

## Тестування

### Локальна перевірка (ПК)

```bash
# Всередину контейнера
docker run -it --rm robot-ros2:latest bash

# Всередині контейнера:
source /opt/ros/jazzy/setup.bash
source /ros2_ws/install/setup.bash

# Перевірити пакети
ros2 pkg list

# Перевірити вузли (будуть помилки GPIO/камери - це нормально)
ros2 run diff_drive_l298n motor_node

# Перевірити топіки
ros2 topic list
```

### На Raspberry Pi

```bash
# Перевірити GPIO
gpioinfo gpiochip4

# Перевірити камеру
v4l2-ctl --list-devices

# Запустити систему
ros2 launch diff_drive_l298n robot_launch.py
```

## Документація

- **DOCKERFILE_DOCUMENTATION.md** - Детальне пояснення кожного рядка Dockerfile
- **PROTOCOL_D_VERIFICATION.md** - Повний протокол локального тестування
- **STAGE_D_RESULTS.md** - Результати етапу D (вимоги та статуси)

## Рішення проблем

### Проблема: `can't open gpiochip4`
**Причина**: На локальному ПК немає GPIO  
**Рішення**: Це нормально для локального тестування. На Pi працюватиме.

### Проблема: `/dev/video0: No such device`
**Причина**: Камера не підключена або недійшла  
**Рішення**: На Pi переконайтесь що камера підключена: `ls /dev/video*`

### Проблема: `lgpio.error: permission denied`
**Причина**: Недостатньо прав для GPIO  
**Рішення**: Запустіть контейнер з `--privileged`

### Проблема: ROS 2 вузли не знаходяться один одного
**Причина**: Різні ROS_DOMAIN_ID  
**Рішення**: Встановіть той самий `ROS_DOMAIN_ID=0` на обох машинах

### Проблема: Пакети не знайдені (`ros2 pkg list` не показує diff_drive)
**Причина**: Пакети не встановлені в контейнері  
**Рішення**: Переконайтесь, що структура `ros2_ws/src` коректна та перебудуйте образ

## Розвиток

Для змін у вихідному коді:

```bash
# Локально на ПК:
1. Змініть файли в ros2_ws/src/
2. Перебудуйте образ: docker build -t robot-ros2:latest .
3. Відправте новий образ на Pi

# Або, з --symlink-install (швидче):
1. Змініть файли в контейнері
2. Перезапустіть вузол
```


## Ліцензія

Apache License 2.0

---

## Контрольний список для Raspberry Pi

- [ ] Docker Engine встановлено
- [ ] GPIO провідники підключені правильно
- [ ] Камера підключена (опціонально)
- [ ] Docker-образ завантажено на Pi
- [ ] Перші тести запущені успішно
- [ ] Мережева комунікація налаштована
- [ ] Система готова до операційних тестів
