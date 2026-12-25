import os
from glob import glob

from setuptools import find_packages, setup

package_name = 'tb3_gezgin_py'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
        (os.path.join('share', package_name, 'maps'), glob('maps/*')),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='kemaloozturk',
    maintainer_email='okemal883@gmail.com',
    description='ROS 2 TurtleBot3 odev: haritada bes noktaya sirayla gezinme (Nav2)',
    license='MIT',
    entry_points={
        'console_scripts': [
            'gezgin = tb3_gezgin_py.gezgin:main',
            'bes_nokta = tb3_gezgin_py.gezgin:main',
        ],
    },
)
