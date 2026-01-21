#!/usr/bin/env python3
"""
OpenManus Task Runner

A comprehensive task runner for common development operations.
Run with --help for usage information.
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path
from typing import List, Optional


class Colors:
    """ANSI color codes for terminal output."""

    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    BLUE = "\033[94m"
    RESET = "\033[0m"
    BOLD = "\033[1m"


def run_command(
    cmd: List[str], cwd: Optional[Path] = None, check: bool = True
) -> subprocess.CompletedProcess:
    """Run a shell command and return the result."""
    print(f"{Colors.BLUE}➜{Colors.RESET} Running: {' '.join(cmd)}")
    try:
        result = subprocess.run(cmd, cwd=cwd, check=check, capture_output=False)
        return result
    except subprocess.CalledProcessError as e:
        print(f"{Colors.RED}✗{Colors.RESET} Command failed with exit code {e.returncode}")
        if not check:
            return e
        sys.exit(e.returncode)


def get_project_root() -> Path:
    """Get the project root directory."""
    return Path(__file__).parent.parent


def task_test(args):
    """Run tests with pytest and coverage."""
    print(f"{Colors.BOLD}Running tests...{Colors.RESET}")
    project_root = get_project_root()

    # Check if tests directory exists
    test_dir = project_root / "tests"
    if not test_dir.exists():
        print(f"{Colors.YELLOW}⚠{Colors.RESET} No tests directory found. Creating one...")
        test_dir.mkdir()
        (test_dir / "__init__.py").touch()
        print(f"{Colors.GREEN}✓{Colors.RESET} Created tests directory")

    cmd = ["pytest"]
    if args.coverage:
        cmd.extend(["--cov=app", "--cov-report=term-missing", "--cov-report=html"])
    if args.verbose:
        cmd.append("-v")
    if args.marker:
        cmd.extend(["-m", args.marker])

    result = run_command(cmd, cwd=project_root, check=False)

    if result.returncode == 0:
        print(f"{Colors.GREEN}✓{Colors.RESET} Tests passed!")
        if args.coverage:
            print(f"{Colors.BLUE}ℹ{Colors.RESET} Coverage report: htmlcov/index.html")
    else:
        print(f"{Colors.RED}✗{Colors.RESET} Tests failed")
        sys.exit(1)


def task_format(args):
    """Format code with black and isort."""
    print(f"{Colors.BOLD}Formatting code...{Colors.RESET}")
    project_root = get_project_root()

    # Run black
    print(f"{Colors.BLUE}Running black...{Colors.RESET}")
    run_command(["black", "."], cwd=project_root)

    # Run isort
    print(f"{Colors.BLUE}Running isort...{Colors.RESET}")
    run_command(["isort", "."], cwd=project_root)

    # Run autoflake
    print(f"{Colors.BLUE}Running autoflake...{Colors.RESET}")
    run_command(
        [
            "autoflake",
            "--remove-all-unused-imports",
            "--recursive",
            "--remove-unused-variables",
            "--in-place",
            ".",
        ],
        cwd=project_root,
    )

    print(f"{Colors.GREEN}✓{Colors.RESET} Code formatted successfully!")


def task_lint(args):
    """Run linters to check code quality."""
    print(f"{Colors.BOLD}Linting code...{Colors.RESET}")
    project_root = get_project_root()

    # Run pre-commit checks
    print(f"{Colors.BLUE}Running pre-commit checks...{Colors.RESET}")
    result = run_command(["pre-commit", "run", "--all-files"], cwd=project_root, check=False)

    if result.returncode == 0:
        print(f"{Colors.GREEN}✓{Colors.RESET} All checks passed!")
    else:
        print(f"{Colors.YELLOW}⚠{Colors.RESET} Some checks failed. Review output above.")
        if not args.fix:
            sys.exit(1)


def task_setup(args):
    """Setup development environment."""
    print(f"{Colors.BOLD}Setting up development environment...{Colors.RESET}")
    project_root = get_project_root()

    # Install dependencies
    print(f"{Colors.BLUE}Installing dependencies...{Colors.RESET}")
    run_command(["pip", "install", "-r", "requirements.txt"], cwd=project_root)

    # Install dev dependencies
    print(f"{Colors.BLUE}Installing dev dependencies...{Colors.RESET}")
    dev_deps = ["pytest", "pytest-cov", "pytest-asyncio", "black", "isort", "autoflake", "pre-commit"]
    run_command(["pip", "install"] + dev_deps, cwd=project_root)

    # Setup pre-commit hooks
    print(f"{Colors.BLUE}Installing pre-commit hooks...{Colors.RESET}")
    run_command(["pre-commit", "install"], cwd=project_root)

    # Create config if not exists
    config_file = project_root / "config" / "config.toml"
    config_example = project_root / "config" / "config.example.toml"
    if not config_file.exists() and config_example.exists():
        print(f"{Colors.BLUE}Creating config file...{Colors.RESET}")
        import shutil

        shutil.copy(config_example, config_file)
        print(f"{Colors.YELLOW}⚠{Colors.RESET} Please edit config/config.toml with your settings")

    print(f"{Colors.GREEN}✓{Colors.RESET} Development environment setup complete!")


def task_clean(args):
    """Clean build artifacts and cache files."""
    print(f"{Colors.BOLD}Cleaning build artifacts...{Colors.RESET}")
    project_root = get_project_root()

    patterns = [
        "**/__pycache__",
        "**/*.pyc",
        "**/*.pyo",
        "**/*.pyd",
        ".pytest_cache",
        ".coverage",
        "htmlcov",
        "dist",
        "build",
        "*.egg-info",
    ]

    import shutil

    for pattern in patterns:
        for path in project_root.glob(pattern):
            if path.is_dir():
                print(f"{Colors.YELLOW}Removing directory:{Colors.RESET} {path.relative_to(project_root)}")
                shutil.rmtree(path)
            elif path.is_file():
                print(f"{Colors.YELLOW}Removing file:{Colors.RESET} {path.relative_to(project_root)}")
                path.unlink()

    print(f"{Colors.GREEN}✓{Colors.RESET} Cleanup complete!")


def task_run(args):
    """Run the application in different modes."""
    print(f"{Colors.BOLD}Running OpenManus...{Colors.RESET}")
    project_root = get_project_root()

    if args.mode == "cli":
        run_command(["python", "main.py"], cwd=project_root)
    elif args.mode == "web":
        run_command(["python", "app.py"], cwd=project_root)
    elif args.mode == "flow":
        run_command(["python", "run_flow.py"], cwd=project_root)


def task_check(args):
    """Run comprehensive project health checks."""
    print(f"{Colors.BOLD}Running project health checks...{Colors.RESET}")

    checks = []

    # Check Python version
    print(f"\n{Colors.BLUE}Checking Python version...{Colors.RESET}")
    py_version = sys.version_info
    if py_version >= (3, 12):
        print(f"{Colors.GREEN}✓{Colors.RESET} Python {py_version.major}.{py_version.minor}.{py_version.micro}")
        checks.append(True)
    else:
        print(f"{Colors.RED}✗{Colors.RESET} Python 3.12+ required (current: {py_version.major}.{py_version.minor})")
        checks.append(False)

    # Check dependencies
    print(f"\n{Colors.BLUE}Checking dependencies...{Colors.RESET}")
    try:
        import fastapi
        import pydantic
        import openai

        print(f"{Colors.GREEN}✓{Colors.RESET} Core dependencies installed")
        checks.append(True)
    except ImportError as e:
        print(f"{Colors.RED}✗{Colors.RESET} Missing dependency: {e.name}")
        checks.append(False)

    # Check config
    print(f"\n{Colors.BLUE}Checking configuration...{Colors.RESET}")
    project_root = get_project_root()
    config_file = project_root / "config" / "config.toml"
    if config_file.exists():
        print(f"{Colors.GREEN}✓{Colors.RESET} Configuration file exists")
        checks.append(True)
    else:
        print(f"{Colors.YELLOW}⚠{Colors.RESET} No config.toml found (using defaults)")
        checks.append(True)

    # Summary
    print(f"\n{Colors.BOLD}Health Check Summary:{Colors.RESET}")
    passed = sum(checks)
    total = len(checks)
    if passed == total:
        print(f"{Colors.GREEN}✓{Colors.RESET} All checks passed ({passed}/{total})")
    else:
        print(f"{Colors.RED}✗{Colors.RESET} {total - passed} check(s) failed")
        sys.exit(1)


def main():
    """Main entry point for the task runner."""
    parser = argparse.ArgumentParser(
        description="OpenManus Task Runner - Automate common development tasks",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Test command
    test_parser = subparsers.add_parser("test", help="Run tests")
    test_parser.add_argument("--coverage", action="store_true", help="Run with coverage report")
    test_parser.add_argument("-v", "--verbose", action="store_true", help="Verbose output")
    test_parser.add_argument("-m", "--marker", help="Run tests matching marker")
    test_parser.set_defaults(func=task_test)

    # Format command
    format_parser = subparsers.add_parser("format", help="Format code")
    format_parser.set_defaults(func=task_format)

    # Lint command
    lint_parser = subparsers.add_parser("lint", help="Run linters")
    lint_parser.add_argument("--fix", action="store_true", help="Attempt to fix issues")
    lint_parser.set_defaults(func=task_lint)

    # Setup command
    setup_parser = subparsers.add_parser("setup", help="Setup development environment")
    setup_parser.set_defaults(func=task_setup)

    # Clean command
    clean_parser = subparsers.add_parser("clean", help="Clean build artifacts")
    clean_parser.set_defaults(func=task_clean)

    # Run command
    run_parser = subparsers.add_parser("run", help="Run the application")
    run_parser.add_argument(
        "mode",
        choices=["cli", "web", "flow"],
        default="cli",
        nargs="?",
        help="Run mode (default: cli)",
    )
    run_parser.set_defaults(func=task_run)

    # Check command
    check_parser = subparsers.add_parser("check", help="Run health checks")
    check_parser.set_defaults(func=task_check)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    # Execute the task
    args.func(args)


if __name__ == "__main__":
    main()
