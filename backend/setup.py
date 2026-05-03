from setuptools import setup, find_packages

setup(
    name='wordcastle',
    version='1.0.0',
    description='单词城堡 - 英语学习文字冒险游戏',
    author='Word Castle Team',
    packages=find_packages(),
    py_modules=['cli', 'database', 'config', 'app'],
    install_requires=[
        'Flask>=3.0.0',
        'Flask-CORS>=4.0.0',
    ],
    entry_points={
        'console_scripts': [
            'wordcastle=cli:main',
        ],
    },
    python_requires='>=3.8',
    classifiers=[
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
    ],
)
