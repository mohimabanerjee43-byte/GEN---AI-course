class PolicyResolver:

    DEFAULT_POLICY = {
        "allow_public_documents": True,
        "allow_private_documents": False,
        "minimum_relevance_score": 0.0,
        "maximum_results": 5
    }

    def __init__(self, custom_policy=None):

        self.policy = self.DEFAULT_POLICY.copy()

        if custom_policy:

            self.policy.update(
                custom_policy
            )

    def get_policy(self):

        return self.policy.copy()

    def resolve_access(
        self,
        document,
        user_context=None
    ):

        user_context = user_context or {}

        metadata = document.get(
            "metadata", {}
        )

        is_public = metadata.get(
            "is_public", True
        )

        if is_public:

            return self.policy[
                "allow_public_documents"
            ]

        if not self.policy[
            "allow_private_documents"
        ]:
            return False

        owner = metadata.get("owner")

        user_id = user_context.get("user_id")

        allowed_roles = metadata.get(
            "allowed_roles"
        )

        user_role = user_context.get(
            "role", "guest"
        )

        if owner and owner == user_id:
            return True

        if allowed_roles is not None:
            return user_role in allowed_roles

        return False

    def update_policy(self, updates):

        self.policy.update(updates)

        return self.policy.copy()