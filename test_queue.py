"""Тесты очереди алертов: без сети и почты, _try_send подменяется заглушкой."""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from router_monitor import notify
from router_monitor.notify import Notifier


class QueueTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        patcher = mock.patch.object(
            notify, "QUEUE_PATH", Path(tmp.name) / "pending.json"
        )
        patcher.start()
        self.addCleanup(patcher.stop)

    def notifier(self):
        return Notifier("smtp.test.local", 465, "u", "p", "from@test", "to@test")

    def test_failed_send_goes_to_queue(self):
        n = self.notifier()
        with mock.patch.object(n, "_try_send", return_value=False):
            ok = n.send("Роутер не отвечает", "тело письма")
        self.assertFalse(ok)
        self.assertEqual(n._pending, [("Роутер не отвечает", "тело письма")])

    def test_queue_survives_restart(self):
        n = self.notifier()
        n._pending = [("тема", "тело")]
        n._save_pending()
        restored = self.notifier()._pending
        self.assertEqual(restored, [("тема", "тело")])

    def test_flush_removes_sent_items(self):
        n = self.notifier()
        n._pending = [("тема", "тело")]
        with mock.patch.object(n, "_try_send", return_value=True):
            n.flush_pending()
        self.assertEqual(n._pending, [])


if __name__ == "__main__":
    unittest.main()
