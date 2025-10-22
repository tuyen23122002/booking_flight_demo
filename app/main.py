from comet import Application
from comet.server.routes import v1 as api_v1
from comet.server.routes import v2 as api_v2

from app.models import UserMetadata

from . import _settings as settings

settings.setup()

__all__ = ["app"]

app = Application(__name__, user_metadata_class=UserMetadata)
app.add_route(api_v1.chat.router_api, prefix="/api")
app.add_route(api_v1.session.router_api, prefix="/api")
app.add_route(api_v1.message.router_api, prefix="/api")
app.add_route(api_v2.message.router_api, prefix="/api/v2", tags=["Message v2"])
