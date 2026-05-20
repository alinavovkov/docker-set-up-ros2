import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'diff_drive_l298n'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # Використовуємо os.path.join та glob для безпечного копіювання файлів
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
        (os.path.join('share', package_name, 'routes'), glob('routes/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    author='Robot Team',
    author_email='robot@example.com',
    maintainer='Robot Team',
    maintainer_email='robot@example.com',
    description='Керування диференціальним приводом через L298N та телеоперування',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'motor_node = diff_drive_l298n.motor_node:main',
            'keyboard_teleop_node = diff_drive_l298n.keyboard_teleop_node:main',
            'route_executor = diff_drive_l298n.route_executor:main',
        ],
    },
)
