"""Append-only Run history and repairable snapshots for trusted local storage.

Call commit/read_locked inside locked(path); pass a schema explicitly.
The owning process must exclusively control the storage directory.
"""
import fcntl
import json
import logging
import os
from contextlib import contextmanager
from uuid import uuid4
from schema import validate

@contextmanager
def locked(path):
    if any((path / name).is_symlink() for name in ('.lock', 'history.jsonl', 'run.json')):
        raise ValueError('Symlink storage rejected')
    with (path / '.lock').open('a') as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield

def snapshot(path, record):
    temporary = path / ('run.' + uuid4().hex + '.tmp')
    with temporary.open('x') as handle:
        json.dump(record, handle, allow_nan=False)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path / 'run.json')

def commit(path, record, schema, stage=None):
    validate(record, schema)
    event = {'at': record['updated_at'], 'stage': stage, 'run': record}
    # A newline before each event preserves a partially written prior event on crash.
    with (path / 'history.jsonl').open('a') as handle:
        handle.write('\n' + json.dumps(event, allow_nan=False) + '\n')
        handle.flush()
        os.fsync(handle.fileno())
    snapshot(path, record)

def read_locked(path, schema):
    history = path / 'history.jsonl'
    latest = None
    if history.exists():
        for line in history.read_text().splitlines():
            if not line.strip():
                continue
            try:
                candidate = json.loads(line)['run']
                validate(candidate, schema)
                if candidate['id'] != path.name:
                    raise ValueError('History id mismatch')
                latest = candidate
            except (ValueError, KeyError, TypeError):
                logging.warning('Incomplete history event preserved for %s', path.name)
    if latest is None:
        raise FileNotFoundError('Run has no committed history')
    # Repair a stale snapshot after interruption without changing history.
    try:
        matches = json.loads((path / 'run.json').read_text()) == latest
    except (OSError, ValueError):
        matches = False
    if not matches:
        snapshot(path, latest)
    return latest
