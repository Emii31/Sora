"""Run the real Java delivery tests without needing the APK packaging toolchain."""
from pathlib import Path
import shutil
import subprocess

import pytest


ROOT = Path(__file__).resolve().parents[1]


def test_java_reminder_delivery_protocol(tmp_path):
    if not shutil.which("javac") or not shutil.which("java"):
        pytest.skip("A JDK is required for the Java delivery tests")
    wrapper = Path.home() / ".gradle/wrapper/dists"
    candidates = sorted(wrapper.glob("gradle-*/*/gradle-*/lib/junit-4*.jar"))
    if not candidates:
        pytest.skip("JUnit from the existing Gradle distribution is required")
    junit = candidates[-1]
    hamcrest = sorted(junit.parent.glob("hamcrest-*.jar"))
    if not hamcrest:
        pytest.skip("Hamcrest from the existing Gradle distribution is required")
    dependency_path = str(junit) + ":" + str(hamcrest[-1])
    sources = ROOT / "miru-mobile/android/app/src"
    compiled = subprocess.run(["javac", "-cp", dependency_path, "-d", str(tmp_path),
        str(sources / "main/java/com/miru/companion/ReminderDelivery.java"),
        str(sources / "test/java/com/miru/companion/ReminderDeliveryTest.java")],
        capture_output=True, text=True, timeout=30)
    assert compiled.returncode == 0, compiled.stdout + compiled.stderr
    result = subprocess.run(["java", "-cp", str(tmp_path) + ":" + dependency_path,
        "org.junit.runner.JUnitCore", "com.miru.companion.ReminderDeliveryTest"],
        capture_output=True, text=True, timeout=15)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "OK (8 tests)" in result.stdout
