"""Unit tests for filetree_state.py — state persistence for self-only mode."""

import json
from pathlib import Path

import pytest


def test_state_path_is_filetree_local_json(tmp_path, monkeypatch):
    """State file should be .filetree.local.json."""
    monkeypatch.chdir(tmp_path)
    import filetree_state
    # STATE_PATH should resolve to .filetree.local.json
    assert filetree_state.STATE_PATH.name == '.filetree.local.json'


def test_state_load_returns_defaults_when_absent(tmp_path, monkeypatch):
    """When state file doesn't exist, return default State object."""
    monkeypatch.chdir(tmp_path)
    import filetree_state
    state = filetree_state.load_state()
    assert state.exclude_lines == []
    assert state.created_files == []
    assert state.managed_outputs == {}


def test_state_load_parses_existing_file(tmp_path, monkeypatch):
    """Load state from .filetree.local.json."""
    monkeypatch.chdir(tmp_path)
    import filetree_state
    Path('.filetree.local.json').write_text(json.dumps({
        'exclude_lines': ['path1', 'path2'],
        'created_files': ['file1.md'],
        'managed_outputs': {'output': 'value'},
    }), encoding='utf-8')
    state = filetree_state.load_state()
    assert state.exclude_lines == ['path1', 'path2']
    assert state.created_files == ['file1.md']
    assert state.managed_outputs == {'output': 'value'}


def test_state_save_writes_to_file(tmp_path, monkeypatch):
    """Save state to .filetree.local.json."""
    monkeypatch.chdir(tmp_path)
    import filetree_state
    state = filetree_state.State(
        exclude_lines=['a', 'b'],
        created_files=['f1'],
        managed_outputs={'k': 'v'},
    )
    filetree_state.save_state(state)
    saved = json.loads(Path('.filetree.local.json').read_text(encoding='utf-8'))
    assert saved['exclude_lines'] == ['a', 'b']
    assert saved['created_files'] == ['f1']
    assert saved['managed_outputs'] == {'k': 'v'}


def test_state_dataclass_defaults(tmp_path, monkeypatch):
    """State should have default empty collections."""
    monkeypatch.chdir(tmp_path)
    import filetree_state
    state = filetree_state.State()
    assert state.exclude_lines == []
    assert state.created_files == []
    assert state.managed_outputs == {}

