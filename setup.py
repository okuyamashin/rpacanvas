"""セットアップスクリプト"""

from setuptools import setup, find_packages
from pathlib import Path

# READMEを読み込み
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

setup(
    name="rpacanvas",
    version="0.1.0",
    description="VSCode拡張の操作説明を自動生成するRPAツール",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="RPA Canvas Contributors",
    author_email="",
    url="https://github.com/yourusername/rpacanvas",
    packages=find_packages(),
    install_requires=[
        "pyautogui>=0.9.54",
        "Pillow>=10.0.0",
        "PyYAML>=6.0",
        "python-dotenv>=1.0.0",
        "click>=8.1.0",
        "Jinja2>=3.1.0",
        "Markdown>=3.4.0",
    ],
    extras_require={
        "openai": ["openai>=1.0.0"],
        "anthropic": ["anthropic>=0.7.0"],
        "dev": [
            "pytest>=7.4.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
        ],
    },
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "rpacanvas=rpacanvas.cli:cli",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Documentation",
        "Topic :: Software Development :: Testing",
    ],
)

