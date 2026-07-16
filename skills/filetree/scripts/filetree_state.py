#!/usr/bin/env python3
"""filetree_state.py — state persistence for self-only mode.

Mirrors filetree_config.py structure but handles .filetree.local.json
(state file, not committed) instead of .filetree.json (config, committed).
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from typing import Optional
from pathlib import Path

STATE_PATH = Path('.filetree.local.json')


@dataclass
class State:
    """Local state for self-only mode tracking in .filetree.local.json.

    exclude_lines: Paths added to .git/info/exclude (for uninstall reversal).
    created_files: Files created by filetree that user didn't have before.
    managed_outputs: Arbitrary metadata managed by wire commands (markers, etc).
    """
    exclude_lines: list[str] = field(default_factory=list)
    created_files: list[str] = field(default_factory=list)
    managed_outputs: dict[str, str] = field(default_factory=dict)


def load_state() -> State:
    """Read .filetree.local.json into a State; absent file means all-default behavior."""
    if not STATE_PATH.exists():
        return State()
    try:
        raw = json.loads(STATE_PATH.read_text(encoding='utf-8'))
    except json.JSONDecodeError as e:
        sys.exit(f"Error: {STATE_PATH} is not valid JSON: {e}")
    if not isinstance(raw, dict):
        sys.exit(f"Error: {STATE_PATH} must be a JSON object, got {type(raw).__name__}")
    
    state = State()
    if 'exclude_lines' in raw:
        if not isinstance(raw['exclude_lines'], list):
            sys.exit(f"Error: {STATE_PATH} `exclude_lines` must be a list of strings")
        state.exclude_lines = [str(x) for x in raw['exclude_lines']]
    if 'created_files' in raw:
        if not isinstance(raw['created_files'], list):
            sys.exit(f"Error: {STATE_PATH} `created_files` must be a list of strings")
        state.created_files = [str(x) for x in raw['created_files']]
    if 'managed_outputs' in raw:
        if not isinstance(raw['managed_outputs'], dict):
            sys.exit(f"Error: {STATE_PATH} `managed_outputs` must be an object")
        state.managed_outputs = {str(k): str(v) for k, v in raw['managed_outputs'].items()}
    
    # Security: Validate all paths are within repo
    for path in state.created_files:
        resolved = Path(path).resolve()
        if not resolved.is_relative_to(Path.cwd().resolve()):
            raise ValueError(f'Invalid path in state: {path}')
    
    return state


def save_state(state: State) -> None:
    """Write state to .filetree.local.json atomically."""
    data = {
        'exclude_lines': state.exclude_lines,
        'created_files': state.created_files,
        'managed_outputs': state.managed_outputs,
    }
    # Atomic write via tempfile + rename (same pattern as filetree.py write_manifest).
    import tempfile
    with tempfile.NamedTemporaryFile(
        mode='w',
        encoding='utf-8',
        dir=Path.cwd(),
        delete=False,
        suffix='.tmp',
    ) as tmp:
        json.dump(data, tmp, ensure_ascii=False, indent=2)
        tmp_path = tmp.name
    
    Path(tmp_path).replace(STATE_PATH)


def delete_state() -> None:
    """Delete .filetree.local.json if it exists."""
    if STATE_PATH.exists():
        STATE_PATH.unlink()
