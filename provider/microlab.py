from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from microlab_client import MicroLabError, check_token


class MicroLabProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        try:
            check_token(credentials.get("apify_api_token", ""))
        except MicroLabError as e:
            raise ToolProviderCredentialValidationError(str(e)) from e
        except Exception as e:  # noqa: BLE001
            raise ToolProviderCredentialValidationError(f"Could not verify token: {type(e).__name__}") from e
