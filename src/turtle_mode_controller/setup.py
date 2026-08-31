from setuptools import find_packages, setup

package_name = 'turtle_mode_controller'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='daniel',
    maintainer_email='daniel@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'manual_mode_server = turtle_mode_controller.manual_mode_server:main',
            'circle_action_server = turtle_mode_controller.circle_action_server:main',
            'trajectory_action_server = turtle_mode_controller.trajectory_action_server:main',
        ],
    },
)
