from extensions import db  # re-exported for convenience: `from models import db`

from models.user import User  # noqa: E402,F401
from models.property import Property, PropertyImage, PropertyVideo  # noqa: E402,F401
from models.favorite import Favorite  # noqa: E402,F401
from models.report import Report  # noqa: E402,F401
