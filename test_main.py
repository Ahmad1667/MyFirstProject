import subprocess
import sys


def test_main():
    result = subprocess.run(
        [sys.executable, "main.py"],
        input="ahmad\n",
        capture_output=True,
        text=True,
        check=True,
    )

    assert "Hello! My AI Development Environment is Ready." in result.stdout
    assert "Welcome ahmad! Python is working perfectly." in result.stdout
