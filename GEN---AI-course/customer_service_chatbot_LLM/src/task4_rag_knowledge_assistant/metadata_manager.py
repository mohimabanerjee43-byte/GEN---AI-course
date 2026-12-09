from datetime import datetime


class MetadataManager:

    def create_metadata(
        self,
        source,
        filename=None,
        extra_metadata=None
    ):

        metadata = {
            "source": source,
            "filename": filename or source,
            "created_at": datetime.now().isoformat(),
            "file_type": (
                filename.split(".")[-1]
                if filename and "." in filename
                else "unknown"
            )
        }

        if extra_metadata:

            metadata.update(
                extra_metadata
            )

        return metadata

    def update_metadata(
        self,
        metadata,
        updates
    ):

        updated = metadata.copy()

        updated.update(updates)

        updated["updated_at"] = (
            datetime.now().isoformat()
        )

        return updated

    def get_metadata(
        self,
        document,
        key
    ):

        return document.get(
            "metadata", {}
        ).get(key)

    def validate_metadata(self, metadata):

        required_fields = [
            "source",
            "filename"
        ]

        errors = []

        for field in required_fields:

            if not metadata.get(field):
                errors.append(
                    f"Missing metadata: {field}"
                )

        return {
            "valid": len(errors) == 0,
            "errors": errors
        }