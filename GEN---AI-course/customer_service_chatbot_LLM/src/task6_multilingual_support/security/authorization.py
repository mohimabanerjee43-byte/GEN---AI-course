class Authorization:
    DEFAULT_PERMISSIONS = {
        "customer": {"own_session:read", "own_session:write"},
        "agent": {"own_session:read", "own_session:write", "sessions:read"},
        "admin": {"*"},
    }

    def __init__(self, role_permissions=None):
        self.permissions = role_permissions or self.DEFAULT_PERMISSIONS

    def is_allowed(self, role, permission):
        granted = self.permissions.get(role, set())
        return "*" in granted or permission in granted

    def require(self, role, permission):
        if not self.is_allowed(role, permission):
            raise PermissionError(f"Role {role!r} cannot perform {permission!r}")
        return True