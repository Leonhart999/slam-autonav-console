from setuptools import find_packages, setup


package_name = 'mower_safety'


setup(
    name=package_name,
    version='0.5.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        (
            'share/ament_index/resource_index/packages',
            ['resource/' + package_name],
        ),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    tests_require=['pytest'],
    zip_safe=True,
    maintainer='凡猫测试学院',
    maintainer_email='course@example.com',
    description='Safety command and cutting blade supervisor.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'safety_node = mower_safety.safety_node:main',
        ],
    },
)
