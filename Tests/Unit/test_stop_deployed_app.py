import os
import signal
from pathlib import Path
from unittest.mock import Mock
from Tools import stop_deployed_app as deploy


def test_only_current_user_exact_deployed_executable_is_selected(tmp_path):
    binary = tmp_path / 'app/BazaDomowa'
    for pid, target in [('101', str(binary)), ('102', str(binary) + ' (deleted)'),
                        ('103', '/usr/bin/python'), ('104', str(binary) + '-other')]:
        proc = tmp_path / pid
        proc.mkdir()
        (proc / 'exe').symlink_to(target)
    assert sorted(deploy.matching_processes(binary, tmp_path)) == [101, 102]


def test_deployment_requests_graceful_stop_and_waits(monkeypatch):
    states = iter([[123], [123], []])
    monkeypatch.setattr(deploy, 'matching_processes', lambda binary: next(states))
    kill, sleep = Mock(), Mock()
    monkeypatch.setattr(os, 'kill', kill)
    monkeypatch.setattr(deploy.time, 'sleep', sleep)
    deploy.main()
    kill.assert_called_once_with(123, signal.SIGTERM)
    sleep.assert_called_once()
