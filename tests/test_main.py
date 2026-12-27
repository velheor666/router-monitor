from unittest.mock import MagicMock, patch

import requests

from router_monitor.main import check_router


def test_router_ok():
    with patch("router_monitor.main.requests.get") as mock_get:
        mock_get.return_value = MagicMock(status_code=200)
        assert check_router("http://192.168.0.1") is True


def test_router_down():
    with patch("router_monitor.main.requests.get") as mock_get:
        mock_get.side_effect = requests.exceptions.ConnectionError("connection refused")
        assert check_router("http://192.168.0.1") is False
