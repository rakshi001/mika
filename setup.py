from setuptools import setup, find_packages

setup(
    name="groq-cli",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "groq>=0.4.0",
        "rich>=13.0.0",
        "click>=8.1.0",
        "python-dotenv>=1.0.0",
        "prompt-toolkit>=3.0.0",
        "pygments>=2.14.0",
    ],
    entry_points={
        "console_scripts": [
            "groq-cli=groq_cli.cli:main",
        ],
    },
    python_requires=">=3.8",
)