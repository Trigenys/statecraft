"""Disposable branch snapshots of a quiescent SQLite reference save.

Adopt SQLite's online backup API (sqlite/sqlite src/backup.c). No replay of
INSERT dumps, no new storage engine. A snapshot covers the main database, not
process-local callbacks, external IO, attached databases or live game saves.
The caller owns synchronization and must build deterministic kernel adapters.
"""
from contextlib import contextmanager
import hashlib
import sqlite3

from runtime_reference import require


def digest(db):
    """Logical snapshot fingerprint for same-schema, same-order local backups."""
    h = hashlib.sha256()
    for line in db.iterdump():
        h.update(line.encode('utf-8'))
        h.update(b'\n')
    return h.hexdigest()


def supported(db):
    require(not db.in_transaction, 'snapshot requires committed state')
    require(db.execute('PRAGMA foreign_keys').fetchone() == (1,), 'foreign keys required')
    require(db.execute('PRAGMA ignore_check_constraints').fetchone() == (0,), 'check constraints required')
    require({r[1] for r in db.execute('PRAGMA database_list')} <= {'main','temp'},
            'attached databases unsupported')
    require(not db.execute('SELECT 1 FROM sqlite_temp_schema LIMIT 1').fetchone(),
            'temporary schema unsupported')


def clone(source):
    supported(source)
    target = sqlite3.connect(':memory:', isolation_level=None)
    try:
        source.backup(target)
        # Backup copies database pages, not connection-level protections.
        target.execute('PRAGMA foreign_keys=ON')
        for name in ('recursive_triggers','trusted_schema'):
            value = source.execute('PRAGMA '+name).fetchone()[0]
            target.execute('PRAGMA '+name+'='+str(value))
        require(not target.execute('PRAGMA foreign_key_check').fetchone(), 'invalid snapshot foreign keys')
        require(target.execute('PRAGMA integrity_check').fetchone() == ('ok',), 'invalid snapshot')
        return target
    except BaseException:
        target.close()
        raise


@contextmanager
def snapshot(source):
    """Freeze one committed main DB and yield independent disposable arms."""
    anchor = clone(source)
    try:
        origin = digest(anchor)
        require(origin == digest(source), 'source changed during capture')
        anchor.execute('PRAGMA query_only=ON')

        @contextmanager
        def fork():
            arm = clone(anchor)
            try:
                require(digest(arm) == origin, 'branch does not match origin')
                yield arm
            finally:
                arm.close()

        yield origin, fork
        require(digest(anchor) == origin, 'snapshot anchor mutated')
    finally:
        anchor.close()
