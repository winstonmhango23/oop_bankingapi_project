from setuptools import setup, find_packages

setup(
    name="banking-api-project",
    version="1.0.0",
    author="Python OOP Developer",
    description="A comprehensive banking API demonstrating advanced OOP concepts",
    packages=find_packages(),
    install_requires=[
        "starlette==0.37.2",
        "uvicorn[standard]==0.29.0",
    ],
    python_requires=">=3.7",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
)