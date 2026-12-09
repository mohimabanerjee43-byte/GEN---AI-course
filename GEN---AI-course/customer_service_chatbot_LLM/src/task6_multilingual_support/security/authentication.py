"""Simple injectable-token authentication; production deployments should use an IdP."""
import hmac

class Authentication:
    def __init__(self, token_map=None):
        self.token_map = dict(token_map or {})

    def authenticate(self, token):
        if not isinstance(token, str) or not token:
            return None
        for known_token, user_id in self.token_map.items():
            if hmac.compare_digest(token, str(known_token)):
                return {"user_id": str(user_id), "authenticated": True}
        return None

    def verify(self, token):
        return self.authenticate(token) is not None