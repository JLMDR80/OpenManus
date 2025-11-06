#!/usr/bin/env python3
"""
OpenManus Environment Setup

Quick environment setup and validation script.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import List, Tuple


class Colors:
    """ANSI color codes for terminal output."""

    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    BLUE = "\033[94m"
    RESET = "\033[0m"
    BOLD = "\033[1m"


def get_project_root() -> Path:
    """Get the project root directory."""
    return Path(__file__).parent.parent


def run_command(cmd: List[str], check: bool = True, cwd: Path = None) -> Tuple[int, str, str]:
    """
    Run a command and return exit code, stdout, stderr.

    Args:
        cmd: Command to run
        check: Whether to raise on non-zero exit
        cwd: Working directory

    Returns:
        Tuple of (exit_code, stdout, stderr)
    """
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd,
            check=check,
            capture_output=True,
            text=True,
        )
        return result.returncode, result.stdout, result.stderr
    except subprocess.CalledProcessError as e:
        return e.returncode, e.stdout, e.stderr


def check_python_version() -> bool:
    """Check if Python version meets requirements."""
    print(f"\n{Colors.BOLD}Checking Python version...{Colors.RESET}")
    version = sys.version_info

    if version >= (3, 12):
        print(
            f"{Colors.GREEN}✓{Colors.RESET} Python {version.major}.{version.minor}.{version.micro} (OK)"
        )
        return True
    else:
        print(
            f"{Colors.RED}✗{Colors.RESET} Python {version.major}.{version.minor}.{version.micro} (Requires 3.12+)"
        )
        print(f"  {Colors.YELLOW}Please upgrade to Python 3.12 or later{Colors.RESET}")
        return False


def check_git() -> bool:
    """Check if git is installed."""
    print(f"\n{Colors.BOLD}Checking Git...{Colors.RESET}")
    code, stdout, _ = run_command(["git", "--version"], check=False)

    if code == 0:
        version = stdout.strip()
        print(f"{Colors.GREEN}✓{Colors.RESET} {version}")
        return True
    else:
        print(f"{Colors.RED}✗{Colors.RESET} Git not found")
        print(f"  {Colors.YELLOW}Please install Git: https://git-scm.com/{Colors.RESET}")
        return False


def check_pip() -> bool:
    """Check if pip is available."""
    print(f"\n{Colors.BOLD}Checking pip...{Colors.RESET}")
    code, stdout, _ = run_command([sys.executable, "-m", "pip", "--version"], check=False)

    if code == 0:
        version = stdout.strip()
        print(f"{Colors.GREEN}✓{Colors.RESET} {version}")
        return True
    else:
        print(f"{Colors.RED}✗{Colors.RESET} pip not found")
        print(f"  {Colors.YELLOW}Please install pip{Colors.RESET}")
        return False


def install_dependencies() -> bool:
    """Install project dependencies."""
    print(f"\n{Colors.BOLD}Installing dependencies...{Colors.RESET}")
    project_root = get_project_root()
    requirements = project_root / "requirements.txt"

    if not requirements.exists():
        print(f"{Colors.RED}✗{Colors.RESET} requirements.txt not found")
        return False

    print(f"{Colors.BLUE}Installing from requirements.txt...{Colors.RESET}")
    code, stdout, stderr = run_command(
        [sys.executable, "-m", "pip", "install", "-r", str(requirements)],
        check=False,
        cwd=project_root,
    )

    if code == 0:
        print(f"{Colors.GREEN}✓{Colors.RESET} Dependencies installed")
        return True
    else:
        print(f"{Colors.RED}✗{Colors.RESET} Failed to install dependencies")
        print(f"  {stderr}")
        return False


def install_dev_dependencies() -> bool:
    """Install development dependencies."""
    print(f"\n{Colors.BOLD}Installing dev dependencies...{Colors.RESET}")

    dev_packages = [
        "pytest>=8.0.0",
        "pytest-cov>=4.1.0",
        "pytest-asyncio>=0.23.0",
        "black==23.1.0",
        "isort==5.12.0",
        "autoflake==2.0.1",
        "pre-commit>=3.0.0",
    ]

    print(f"{Colors.BLUE}Installing: {', '.join(dev_packages)}{Colors.RESET}")
    code, stdout, stderr = run_command(
        [sys.executable, "-m", "pip", "install"] + dev_packages,
        check=False,
    )

    if code == 0:
        print(f"{Colors.GREEN}✓{Colors.RESET} Dev dependencies installed")
        return True
    else:
        print(f"{Colors.RED}✗{Colors.RESET} Failed to install dev dependencies")
        print(f"  {stderr}")
        return False


def setup_pre_commit() -> bool:
    """Setup pre-commit hooks."""
    print(f"\n{Colors.BOLD}Setting up pre-commit hooks...{Colors.RESET}")
    project_root = get_project_root()

    code, stdout, stderr = run_command(
        ["pre-commit", "install"],
        check=False,
        cwd=project_root,
    )

    if code == 0:
        print(f"{Colors.GREEN}✓{Colors.RESET} Pre-commit hooks installed")
        return True
    else:
        print(f"{Colors.YELLOW}⚠{Colors.RESET} Failed to install pre-commit hooks")
        print(f"  {stderr}")
        return False


def setup_config() -> bool:
    """Setup configuration file."""
    print(f"\n{Colors.BOLD}Setting up configuration...{Colors.RESET}")
    project_root = get_project_root()
    config_dir = project_root / "config"
    config_file = config_dir / "config.toml"
    example_file = config_dir / "config.example.toml"

    if config_file.exists():
        print(f"{Colors.GREEN}✓{Colors.RESET} config.toml already exists")
        return True

    if not example_file.exists():
        print(f"{Colors.YELLOW}⚠{Colors.RESET} config.example.toml not found")
        return False

    try:
        shutil.copy(example_file, config_file)
        print(f"{Colors.GREEN}✓{Colors.RESET} Created config.toml from example")
        print(
            f"{Colors.YELLOW}⚠{Colors.RESET} Please edit config/config.toml with your API keys and settings"
        )
        return True
    except Exception as e:
        print(f"{Colors.RED}✗{Colors.RESET} Failed to create config.toml: {e}")
        return False


def create_directories() -> bool:
    """Create necessary directories."""
    print(f"\n{Colors.BOLD}Creating project directories...{Colors.RESET}")
    project_root = get_project_root()

    directories = [
        project_root / "logs",
        project_root / "data",
        project_root / "workspace",
        project_root / "tests",
        project_root / "tests" / "agent",
        project_root / "tests" / "tool",
    ]

    for directory in directories:
        if not directory.exists():
            directory.mkdir(parents=True, exist_ok=True)
            print(f"{Colors.GREEN}✓{Colors.RESET} Created {directory.relative_to(project_root)}")
        else:
            print(f"  {directory.relative_to(project_root)} (exists)")

    # Create __init__.py files for tests
    init_files = [
        project_root / "tests" / "__init__.py",
        project_root / "tests" / "agent" / "__init__.py",
        project_root / "tests" / "tool" / "__init__.py",
    ]

    for init_file in init_files:
        if not init_file.exists():
            init_file.touch()

    return True


def verify_installation() -> bool:
    """Verify that key packages are installed."""
    print(f"\n{Colors.BOLD}Verifying installation...{Colors.RESET}")

    required_packages = [
        "fastapi",
        "pydantic",
        "openai",
        "loguru",
        "tenacity",
        "browser_use",
        "playwright",
    ]

    all_installed = True
    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
            print(f"{Colors.GREEN}✓{Colors.RESET} {package}")
        except ImportError:
            print(f"{Colors.RED}✗{Colors.RESET} {package} (missing)")
            all_installed = False

    return all_installed


def install_playwright_browsers() -> bool:
    """Install Playwright browsers."""
    print(f"\n{Colors.BOLD}Installing Playwright browsers...{Colors.RESET}")
    print(f"{Colors.BLUE}This may take a few minutes...{Colors.RESET}")

    code, stdout, stderr = run_command(
        ["playwright", "install", "chromium"],
        check=False,
    )

    if code == 0:
        print(f"{Colors.GREEN}✓{Colors.RESET} Playwright browsers installed")
        return True
    else:
        print(f"{Colors.YELLOW}⚠{Colors.RESET} Failed to install Playwright browsers")
        print(f"  You may need to run: playwright install")
        return False


def print_next_steps():
    """Print next steps after setup."""
    print(f"\n{Colors.BOLD}{Colors.GREEN}Setup Complete!{Colors.RESET}")
    print(f"\n{Colors.BOLD}Next steps:{Colors.RESET}")
    print(f"1. Edit {Colors.BLUE}config/config.toml{Colors.RESET} with your API keys")
    print(f"2. Run the application:")
    print(f"   {Colors.BLUE}python main.py{Colors.RESET}          # CLI mode")
    print(f"   {Colors.BLUE}python app.py{Colors.RESET}           # Web mode")
    print(f"   {Colors.BLUE}python run_flow.py{Colors.RESET}      # Flow mode")
    print(f"3. Run tests:")
    print(f"   {Colors.BLUE}python workflow/tasks.py test{Colors.RESET}")
    print(f"4. Format code:")
    print(f"   {Colors.BLUE}python workflow/tasks.py format{Colors.RESET}")
    print(f"\n{Colors.BOLD}Documentation:{Colors.RESET}")
    print(f"  {Colors.BLUE}README.md{Colors.RESET}               # Project overview")
    print(f"  {Colors.BLUE}workflow/README.md{Colors.RESET}      # Workflow tools")
    print(f"\n{Colors.BOLD}Useful commands:{Colors.RESET}")
    print(f"  {Colors.BLUE}python workflow/tasks.py --help{Colors.RESET}    # See all available tasks")
    print(f"  {Colors.BLUE}python workflow/scaffold.py --help{Colors.RESET} # Generate new agents/tools")


def main():
    """Main entry point for environment setup."""
    print(f"{Colors.BOLD}=== OpenManus Environment Setup ==={Colors.RESET}")
    print(f"\nThis script will:")
    print(f"  - Verify system requirements")
    print(f"  - Install dependencies")
    print(f"  - Setup development tools")
    print(f"  - Configure the project")

    # Track success of each step
    checks = []

    # System checks
    checks.append(check_python_version())
    checks.append(check_git())
    checks.append(check_pip())

    # If any system check failed, exit
    if not all(checks):
        print(f"\n{Colors.RED}Setup failed. Please fix the above issues and try again.{Colors.RESET}")
        sys.exit(1)

    # Installation steps
    steps = []
    steps.append(install_dependencies())
    steps.append(install_dev_dependencies())
    steps.append(setup_pre_commit())
    steps.append(setup_config())
    steps.append(create_directories())
    steps.append(verify_installation())
    steps.append(install_playwright_browsers())

    # Print summary
    print(f"\n{Colors.BOLD}=== Setup Summary ==={Colors.RESET}")
    successful = sum(steps)
    total = len(steps)
    print(f"{Colors.BOLD}{successful}/{total} steps completed{Colors.RESET}")

    if successful == total:
        print_next_steps()
        sys.exit(0)
    else:
        print(
            f"\n{Colors.YELLOW}⚠{Colors.RESET} Some steps failed. Please review the output above."
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
