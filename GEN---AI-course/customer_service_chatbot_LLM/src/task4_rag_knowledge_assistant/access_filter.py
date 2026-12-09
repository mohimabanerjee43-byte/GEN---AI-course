class AccessFilter:

    def __init__(self):
        pass

    def check_access(self, document, user_context=None):

        user_context = user_context or {}

        metadata = document.get(
            "metadata", {}
        )

        allowed_roles = metadata.get(
            "allowed_roles"
        )

        user_role = user_context.get(
            "role", "guest"
        )

        if allowed_roles is not None:

            if user_role not in allowed_roles:
                return False

        owner = metadata.get("owner")

        user_id = user_context.get(
            "user_id"
        )

        is_public = metadata.get(
            "is_public", True
        )

        if owner and owner != user_id and not is_public:
            return False

        return True

    def filter_documents(
        self,
        documents,
        user_context=None
    ):

        return [
            document
            for document in documents
            if self.check_access(
                document,
                user_context
            )
        ]