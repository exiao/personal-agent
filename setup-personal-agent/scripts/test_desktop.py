"""Offline lifecycle tests; no real desktop, Board or scheduler."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import desktop as d

KEY = 'agent-ui-12-1'
BRIEF = dict(app='Calculator', action='Multiply 21 by 8', verify='Read display', stop='Busy')


class TestDesktop(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        home = Path(temp.name)
        self.lock = self.start(patch.object(d, 'locked', return_value=True))
        self.start(patch.object(d.subprocess, 'run'))
        self.start(patch.multiple(d, ROOT=home/'jobs', CODEX=home/'desktop'))
        (d.CODEX/'automations').mkdir(parents=True)
        (d.CODEX/'sqlite').mkdir()
        self.db = sqlite3.connect(d.CODEX/'sqlite/codex.db')
        self.addCleanup(self.db.close)
        self.db.executescript('CREATE TABLE automations(id,status,next_run_at,rrule,prompt);'
                              'CREATE TABLE automation_runs(automation_id,thread_id,status);')

    def start(self, p):
        self.addCleanup(p.stop)
        return p.start()

    def test_direct_and_exclusion(self):
        self.lock.return_value = False
        self.assertEqual(d.submit(KEY, BRIEF)['route'], 'direct')
        self.assertFalse(list((d.CODEX/'automations').iterdir()))
        self.assertRaises(ValueError, d.submit, 'agent-ui-18-1', BRIEF)
        self.lock.return_value = True
        self.assertRaises(ValueError, d.begin, KEY)
        self.lock.return_value = False
        self.assertEqual(d.begin(KEY), {'GO': BRIEF})
        self.assertRaises(FileExistsError, d.begin, KEY)
        d.retire(KEY)
        self.assertRaises(FileExistsError, d.submit, KEY, BRIEF)
        self.assertFalse((d.ROOT/'active').exists())

    def test_locked_needs_permission(self):
        with self.assertRaisesRegex(ValueError, 'not authorized'):
            d.submit(KEY, BRIEF)
        self.assertFalse((d.ROOT/KEY).exists())
        self.assertFalse((d.CODEX/'automations'/KEY).exists())
        self.assertEqual(d.submit(KEY, BRIEF, True)['route'], 'native')

    def test_one_shot(self):
        result = d.submit(KEY, BRIEF, True)
        self.assertEqual(result['route'], 'native')
        job = d.read(KEY)['job']
        config = d.CODEX/'automations'/KEY/'automation.toml'
        self.assertIn('COUNT=1"', config.read_text())
        self.assertIn('begin 12-1', job['prompt'])
        self.assertNotIn(BRIEF['action'], config.read_text())
        self.assertRaises(ValueError, d.begin, KEY)
        self.assertRaises(ValueError, d.retire, KEY)
        self.db.execute('INSERT INTO automations VALUES(?,?,?,?,?)',
                        (KEY, 'ACTIVE', None, job['rrule'], job['prompt']))
        self.db.execute('INSERT INTO automation_runs VALUES(?,?,?)', (KEY, 'thread', 'IN_PROGRESS'))
        self.db.commit()
        with patch.object(d.time, 'time', return_value=result['due']+10):
            self.assertEqual(d.begin(KEY)['GO'], BRIEF)
            self.assertRaises(FileExistsError, d.begin, KEY)
            self.assertRaises(ValueError, d.retire, KEY)
        self.db.execute("UPDATE automation_runs SET status='PENDING_REVIEW'")
        self.db.commit()
        d.retire(KEY)
        self.assertIn('status = "PAUSED"', config.read_text())
        self.assertRaises(ValueError, d.submit, KEY, BRIEF, True)

    def test_no_registration(self):
        result = d.submit(KEY, BRIEF, True)
        self.db.execute('INSERT INTO automation_runs VALUES(?,?,?)', (KEY, 'thread', 'IN_PROGRESS'))
        self.db.commit()
        with patch.object(d.time, 'time', return_value=result['due']+2):
            self.assertRaises(ValueError, d.begin, KEY)
        self.assertFalse(d.status(KEY)['begun'])

    def test_missing_run_recovery(self):
        result = d.submit(KEY, BRIEF, True)
        self.assertRaises(ValueError, d.retire, KEY)
        with patch.object(d.time, 'time', return_value=result['expires']):
            d.retire(KEY)
        self.assertFalse((d.ROOT/'active').exists())
        self.assertRaises(FileExistsError, d.submit, KEY, BRIEF, True)

    def test_failed_reservation_is_not_active(self):
        with patch.object(d.os, 'link', side_effect=OSError):
            self.assertRaises(OSError, d.submit, KEY, BRIEF, True)
        self.assertFalse((d.ROOT/'active').exists())
        self.assertFalse((d.CODEX/'automations'/KEY).exists())

    def test_malformed_and_stale(self):
        self.assertRaises(ValueError, d.submit, KEY, dict(BRIEF, action='extra\nline'))
        self.lock.return_value = False
        result = d.submit(KEY, BRIEF)
        with patch.object(d.time, 'time', return_value=result['expires']):
            self.assertRaises(ValueError, d.begin, KEY)
        self.assertFalse(d.status(KEY)['begun'])
