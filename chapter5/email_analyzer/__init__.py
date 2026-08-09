from .main import advanced_email_analyzer
from .root_agent import root_agent

# Preserve the public name used by the chapter package while exporting the
# analyzer that actually exists in ``main.py``.
email_analyzer = advanced_email_analyzer

__all__ = ["advanced_email_analyzer", "email_analyzer", "root_agent"]
