import sys
import os
from unittest.mock import MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# Mock TicketStatus enum and models module to enable service import
_mock_ticket_status = MagicMock()
_mock_ticket_status.CANCELLED = "cancelled"
_mock_ticket_status.USED = "used"
_mock_ticket_status.PURCHASED = "purchased"
_mock_ticket_status.RESERVED = "reserved"

_mock_models = MagicMock()
_mock_models.TicketStatus = _mock_ticket_status

sys.modules.setdefault("models", _mock_models)
sys.modules.setdefault("sqlmodel", MagicMock())
sys.modules.setdefault("schemas", MagicMock())
sys.modules.setdefault("schemas.ticket", MagicMock())
