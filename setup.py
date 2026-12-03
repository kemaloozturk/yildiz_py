from setuptools import find_packages, setup

package_name = 'yildiz_py'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    package_data={'': ['py.typed']},
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='kemaloozturk',
    maintainer_email='okemal883@gmail.com',
    description='Turtlesim ile 5 koseli yildiz cizen ROS 2 paketi',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'yildiz_node = yildiz_py.yildiz_node:main',
            'yildiz = yildiz_py.yildiz_node:main',
        ],
    },
)
