"""Ensure physical qualification refuses to replace another app or use a busy backend."""
from pathlib import Path
from unittest.mock import Mock

import pytest

from scripts import qualify_android_reminders as qualifier


@pytest.mark.parametrize("existing", [qualifier.TARGET, qualifier.TEST])
def test_existing_app_is_preserved_without_install_or_other_device_actions(tmp_path, monkeypatch, existing):
    monkeypatch.setattr(qualifier, "apk_identity", lambda aapt, apk: qualifier.TARGET if apk.name == "app.apk" else qualifier.TEST)
    monkeypatch.setattr(qualifier, "packages", lambda: {qualifier.VOICE, existing})
    device = Mock(side_effect=AssertionError("An existing app must not be touched"))
    monkeypatch.setattr(qualifier, "adb", device)
    with pytest.raises(RuntimeError, match="Refusing to replace"):
        qualifier.qualify(Path("app.apk"), Path("test.apk"), Path("aapt"), tmp_path)
    device.assert_not_called()


def test_wrong_application_id_stops_before_device_access(tmp_path, monkeypatch):
    monkeypatch.setattr(qualifier, "apk_identity", lambda *args: qualifier.VOICE)
    device = Mock(side_effect=AssertionError("Wrong APK must not be installed"))
    monkeypatch.setattr(qualifier, "adb", device)
    with pytest.raises(RuntimeError, match="standard-package"):
        qualifier.qualify(Path("app.apk"), Path("test.apk"), Path("aapt"), tmp_path)
    device.assert_not_called()


def test_occupied_backend_is_not_stopped_or_replaced(tmp_path, monkeypatch):
    monkeypatch.setattr(qualifier, "apk_identity", lambda aapt, apk: qualifier.TARGET if apk.name == "app.apk" else qualifier.TEST)
    monkeypatch.setattr(qualifier, "packages", lambda: {qualifier.VOICE})
    monkeypatch.setattr(qualifier, "voice_fingerprint", lambda: "a" * 64)
    monkeypatch.setattr(qualifier.subprocess, "run", Mock(return_value=Mock(returncode=0)))
    device = Mock(side_effect=AssertionError("Busy backend must not be interrupted"))
    monkeypatch.setattr(qualifier, "adb", device)
    with pytest.raises(RuntimeError, match="already occupied"):
        qualifier.qualify(Path("app.apk"), Path("test.apk"), Path("aapt"), tmp_path)
    device.assert_not_called()
