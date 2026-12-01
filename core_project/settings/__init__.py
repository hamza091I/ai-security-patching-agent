"""Settings are split by topic so each file stays small and easy to read."""
from dotenv import load_dotenv

load_dotenv()

from .base import *  # noqa: E402,F401,F403
from .database import *  # noqa: E402,F401,F403
from .cache import *  # noqa: E402,F401,F403
from .security import *  # noqa: E402,F401,F403
from .api import *  # noqa: E402,F401,F403
from .services import *  # noqa: E402,F401,F403
from .logs import *  # noqa: E402,F401,F403
