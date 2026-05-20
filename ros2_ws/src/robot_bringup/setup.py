from setuptools import find_packages, setup

package_name = 'robot_bringup'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/robot_bringup.launch.py', 'launch/system.launch.py']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    author='Robot Team',
    author_email='robot@example.com',
    maintainer='Robot Team',
    maintainer_email='robot@example.com',
    description='Запуск всіх вузлів робота - з одного місця',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={},
)
