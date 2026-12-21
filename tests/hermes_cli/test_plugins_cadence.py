"""Tests: the plugin update-check cadence — clock-gated, receipt-surfaced,
apply-explicit. All seams injected; hermetic."""

from __future__ import annotations

import time

import pytest

import hermes_cli.plugins_cadence as cad


@pytest.fixture
def homed(tmp_path, monkeypatch):
    """Cadence state (markers) inside a temp hermes home."""
    import hermes_constants

    monkeypatch.setattr(hermes_constants, "get_hermes_home", lambda: tmp_path)
    return tmp_path


class _Result:
    def __init__(self, name, klass="git", update_available=None, needs_fixing=None):
        self.name = name
        self.klass = klass
        self.update_available = update_available
        self.needs_fixing = needs_fixing
        self.current = self.latest = self.min_hermes = None

    def to_json(self):
        return {"name": self.name, "class": self.klass}





def test_clock_gate_due_when_never_run(homed):
    assert cad.check_due(now=1000.0, interval_hours=24) is True


def test_clock_gate_not_due_within_interval(homed, monkeypatch):
    marker = homed / "plugin-update-checks"
    marker.mkdir()
    (marker / "last-run").write_text("x", encoding="utf-8")
    # fresh mtime
    recent = time.time() - 100
    import os

    os.utime(marker / "last-run", (recent, recent))
    assert cad.check_due(now=time.time(), interval_hours=24) is False


def test_zero_interval_disables(homed):
    assert cad.check_due(now=time.time(), interval_hours=0) is False


def test_interval_reads_config(homed):
    assert cad.check_interval_hours(lambda s, k: None) == 24
    assert cad.check_interval_hours(lambda s, k: 6) == 6.0
    assert cad.check_interval_hours(lambda s, k: 0) == 0.0
    assert cad.check_interval_hours(lambda s, k: "garbage") == 24


def test_run_writes_receipt_and_marker(homed):
    import pm.receipt as receipts
    calls = []
    def checks(directory):
        calls.append(directory)
        return [_Result("plug", update_available=True)]
    result = cad.run_scheduled_check(run_checks_fn=checks, plugins_dir=homed / "plugins")
    assert result[0].name == "plug"
    assert receipts.latest()["outcome"] == "updates-available"
    assert cad.run_scheduled_check(run_checks_fn=checks, plugins_dir=homed / "plugins") is None
    assert len(calls) == 1


def test_damaged_install_records_do_not_stop_the_scheduled_check(homed):
    """An install-metadata file that is not valid UTF-8 used to raise out of the pre-check snapshot,
    before the check could write its receipt or marker, so every housekeeping tick retried silently.
    A damaged file now reads as no records: the check still runs, records its receipt and backs off."""
    import pm.receipt as receipts

    plugins = homed / "plugins"
    plugins.mkdir()
    (plugins / ".install-metadata.json").write_bytes(b"\xff\xfe{not utf-8")
    calls = []

    def checks(directory):
        calls.append(directory)
        return [_Result("plug", update_available=True)]

    assert cad.run_scheduled_check(run_checks_fn=checks, plugins_dir=plugins)[0].name == "plug"
    assert receipts.latest()["outcome"] == "updates-available"
    assert cad.run_scheduled_check(run_checks_fn=checks, plugins_dir=plugins) is None
    assert len(calls) == 1


@pytest.mark.parametrize('enabled', [False, True])
def test_auto_apply_selects_only_updateable_git_and_persists_receipt(homed, enabled, caplog):
    from pm import receipt
    applied = []
    rows = [_Result('gitplug', update_available=True),
            _Result('pipplug', klass='pip', update_available=True),
            _Result('broken', needs_fixing='mismatch')]
    cad.run_scheduled_check(run_checks_fn=lambda _: rows, plugins_dir=homed / 'plugins',
                            apply_updates_fn=applied.append,
                            config_get=lambda section, key: enabled if key == 'auto_apply' else 24)
    assert applied == (['gitplug'] if enabled else [])
    assert receipt.latest()['outcome'] == 'updates-available'
    assert 'broken' in caplog.text and 'trust-update-url' in caplog.text


@pytest.mark.parametrize('failed', [False, True])
def test_housekeeping_runs_real_cadence_and_backs_off(homed, monkeypatch, caplog, failed):
    import gateway.run as gateway
    from hermes_cli import plugins_auto_update, plugins_updates, plugins_cmd
    from pm import receipt

    calls, applied = [], []
    def checks(directory):
        calls.append(directory)
        if failed:
            raise OSError('offline')
        return [_Result('plug', update_available=True)]
    monkeypatch.setattr(plugins_updates, 'run_checks', checks)
    monkeypatch.setattr(plugins_cmd, '_plugins_dir', lambda: homed / 'plugins')
    monkeypatch.setattr(plugins_auto_update, 'apply_unattended', lambda name, **kwargs: applied.append((name, kwargs)))
    monkeypatch.setattr(cad, 'auto_apply_enabled', lambda *_: True)
    for _ in range(2):
        gateway._housekeeping_chore('Plugin update check', gateway._housekeeping_plugin_update_check)
    assert calls == [homed / 'plugins']
    assert applied == ([] if failed else [('plug', {})])
    saved = receipt.latest()
    assert saved['outcome'] == ('failed' if failed else 'updates-available')
    assert saved['exit_code'] == int(failed)
    assert (homed / 'plugin-update-checks/last-run').is_file()
    if failed:
        assert saved['warnings'][0]['message'] in caplog.text


@pytest.mark.parametrize("move", ("delete", "rename"))
def test_marker_write_skips_a_deleted_or_renamed_profile_home(tmp_path, monkeypatch, move):
    import hermes_constants
    from tests.fixtures.dead_profile_home import dead_named_home

    home = dead_named_home(tmp_path, move)
    monkeypatch.setattr(hermes_constants, "get_hermes_home", lambda: home)
    with pytest.raises(FileNotFoundError, match="Named profile home does not exist"):
        cad._markers_dir()
    cad.record_check_results([], {})  # its writer catches OSError: the write is skipped, not raised
    assert not home.exists()


@pytest.mark.parametrize('raw, expected', [('false', False), ('"false"', False), ('"no"', False),
                                           ('"0"', False), ('true', True), ('"true"', True), (None, True)])
def test_auto_apply_reads_quoted_words_as_the_word(tmp_path, monkeypatch, raw, expected):
    """`hermes config set plugins.auto_apply '"false"'` and a hand-edited `auto_apply: "false"`
    store the STRING "false"; a raw bool() read it as enabled and applied updates unattended.
    A config that never set the key (None) gets the default: on."""
    monkeypatch.setenv('HERMES_HOME', str(tmp_path))
    body = 'plugins:\n  clone_timeout_seconds: 300\n' if raw is None else f'plugins:\n  auto_apply: {raw}\n'
    (tmp_path / 'config.yaml').write_text(body, encoding='utf-8')
    assert cad.auto_apply_enabled() is expected
    if raw is None:  # the readers without merged defaults (gateway, TUI) land on the same answer
        assert cad.auto_apply_enabled(lambda _section, _key: None) is True


def test_multiplex_plugin_check_is_bounded_per_tick_and_shares_one_catalog_snapshot(tmp_path, monkeypatch):
    """A multiplexed gateway serves every profile home: a restart can leave dozens of markers stale
    at once, so one housekeeping tick checks at most ``_PLUGIN_UPDATE_CHECK_PROFILES_PER_TICK`` DUE
    profiles (the rest stay due for the next tick) and the whole pass shares ONE live-catalog
    snapshot (``refresh_catalog_once``) instead of fetching the 2-6 MB document per profile."""
    from contextlib import contextmanager
    from types import SimpleNamespace

    import gateway.code_skew as code_skew
    import gateway.run as gateway
    from hermes_cli import plugin_catalog

    homes = [(f"p{i}", tmp_path / f"home{i}") for i in range(5)]
    for _name, home in homes:
        home.mkdir()
    done, seen, inside_refresh, current = set(), [], [], {"home": None}

    @contextmanager
    def scope(home):
        current["home"] = home
        try:
            yield
        finally:
            current["home"] = None

    def check_due():
        return current["home"] not in done

    def gateway_check(log=None):
        seen.append(current["home"])
        inside_refresh.append(plugin_catalog._update_catalog.get() is not None)
        done.add(current["home"])

    monkeypatch.setattr(code_skew, "detect_code_skew", lambda: None)
    monkeypatch.setattr(gateway, "_multiplex_profile_homes", lambda config: homes)
    monkeypatch.setattr(gateway, "_profile_runtime_scope", scope)
    monkeypatch.setattr(cad, "check_due", check_due)
    monkeypatch.setattr(cad, "maybe_run_gateway_check", gateway_check)
    runner = SimpleNamespace(config=SimpleNamespace(multiplex_profiles=True))

    limit = gateway._PLUGIN_UPDATE_CHECK_PROFILES_PER_TICK
    gateway._housekeeping_plugin_update_check(runner)
    assert seen == [home for _name, home in homes[:limit]]
    assert inside_refresh == [True] * limit

    gateway._housekeeping_plugin_update_check(runner)  # the profiles still due, next tick
    assert seen == [home for _name, home in homes]
    assert done == {home for _name, home in homes}
