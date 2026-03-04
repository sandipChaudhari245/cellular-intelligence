from setuptools import setup, find_packages

setup(
    name="cellular-intelligence",
    version="1.0.0",
    author="Sandip S. Chaudhari",
    author_email="sandip.chaudhari22@gmail.com",
    description="A Bio-Inspired Framework for Scalable Agentic AI Systems",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/sandip24/cellular-intelligence",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "numpy>=1.21.0",
        "matplotlib>=3.5.0",
    ],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
)
