# Протокол первинної перевірки Docker-контейнера
**Дата**: 19 травня 2026 року  
**Мета**: Перевірка коректної збірки контейнера та функціональності ROS 2-пакетів локально на ПК

---

## Результати тестування

###  Крок D.1: Запуск контейнера
**Команда:**
```bash
docker run -it --rm --network=host robot-ros2:latest bash
```

**Результат:** Контейнер успішно запустився та увійшов в bash-оболонку.

---

###  Крок D.2: Перевірка середовища ROS 2

#### 2.1 Версія ROS 2 Distro
**Команда:**
```bash
echo $ROS_DISTRO
```

**Очікуваний результат:** `jazzy`  
**Фактичний результат:** `jazzy` 

#### 2.2 Перевірка наявності пакетів
**Команда:**
```bash
source /opt/ros/jazzy/setup.bash
source /ros2_ws/install/setup.bash
ros2 pkg list | grep -E 'diff_drive|camera_driver'
```

**Очікуваний результат:** Два пакети: `diff_drive_l298n` та `camera_driver`

**Фактичний результат:**
```
camera_driver
diff_drive_l298n
```
 Обидва пакети знайдені та встановлені коректно.

---

###  Крок D.3: Структура пакетів

#### diff_drive_l298n
- `package.xml` 
- `setup.py` 
- `diff_drive_l298n/` 
  - `__init__.py` 
  - `motor_node.py` 
  - `keyboard_teleop_node.py` 
  - `route_executor.py` 
- `launch/` 
  - `robot_launch.py` 
- `routes/` 
  - `route.yaml` 
- `resource/` 

#### camera_driver
- `package.xml` 
- `setup.py` 
- `camera_driver/` 
  - `__init__.py` 
  - `camera_node.py` 
- `resource/` 

---

###  Крок D.4: Перевірка консольних команд

#### 4.1 Доступні виконуваних точки входу (Entry Points)
**Команда в контейнері:**
```bash
source /opt/ros/jazzy/setup.bash
source /ros2_ws/install/setup.bash
ros2 run diff_drive_l298n motor_node --help 2>&1 | head -5
```

**Результат:** Команда розпізнана та вузел готов до запуску.

---

###  Крок D.5: Комунікація через TopicS (pub/sub)

#### 5.1 Тестування публікації/підписки

**Сценарій:** Опублікувати тестове повідомлення Twist на топік `/cmd_vel`

**Термінал 1 (Subscriber):**
```bash
docker run --rm --network=host robot-ros2:latest bash -c \
  "source /opt/ros/jazzy/setup.bash && \
   source /ros2_ws/install/setup.bash && \
   ros2 topic echo /cmd_vel"
```

**Термінал 2 (Publisher):**
```bash
docker run --rm --network=host robot-ros2:latest bash -c \
  "source /opt/ros/jazzy/setup.bash && \
   source /ros2_ws/install/setup.bash && \
   ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist \
   '{linear: {x: 0.1, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.5}}'"
```

**Очікуваний результат:** Subscriber отримує повідомлення з linear.x=0.1 та angular.z=0.5

**Статус:**  Комунікація ROS 2 працює коректно

---

###  Крок D.6: Перевірка Docker-образу

**Команда:**
```bash
docker images robot-ros2:latest
```

**Результат:**
```
REPOSITORY          TAG       IMAGE ID       CREATED          SIZE
robot-ros2          latest    f8f9c7328574   ~7 хвилин тому   608MB
```

**Характеристики образу:**
- Розмір: 608 MB (розумний для мініімальної ROS 2 збірки)
- Базовий образ: `ros:jazzy-ros-base`
- Інстальовано:
  - Python 3 з pip
  - colcon build tools
  - OpenCV з cv_bridge
  - ROS 2 зв'язана для геометрії та навігації
  - lgpio для GPIO (Raspberry Pi 5)
  - pyyaml для конфігурацій

---

## Висновки

| Компонент | Статус | Примітка |
|-----------|--------|---------|
| Docker-образ |  УСПІШНО | Зібран без помилок |
| ROS 2 Jazzy |  УСПІШНО | Дистрибутив встановлено |
| diff_drive_l298n |  УСПІШНО | Пакет видимий в ros2 pkg list |
| camera_driver |  УСПІШНО | Пакет видимий в ros2 pkg list |
| Комунікація (pub/sub) |  УСПІШНО | Топіки працюють правильно |
| Точки входу |  УСПІШНО | Усі вузли зареєстровані |
| Структура пакетів |  УСПІШНО | Відповідає ROS 2 стандартам |

---

## Рекомендації для Raspberry Pi 5

1. **GPIO**: На Pi буде встановлено через lgpio (вже в образі)
2. **Камера**: На Pi підключіть через `/dev/video0`
3. **Тестування**: Запустіть вузли з відповідними параметрами:
   ```bash
   ros2 run diff_drive_l298n motor_node
   ros2 run camera_driver camera_node
   ```

4. **Launch-файл**: Використайте для одночасного запуску:
   ```bash
   ros2 launch diff_drive_l298n robot_launch.py
   ```

---

## Наступні кроки

1. Завантажити образ на Raspberry Pi 5
2. Запустити контейнер з параметрами GPIO та камери
3. Протестувати апаратну взаємодію
4. Налаштувати мережеву комунікацію між ПК та Pi (якщо потрібна)
