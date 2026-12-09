class DocumentChunker:

    def __init__(
        self,
        chunk_size=500,
        chunk_overlap=50
    ):

        if chunk_size <= 0:
            raise ValueError(
                "Chunk size must be positive"
            )

        if chunk_overlap < 0:
            raise ValueError(
                "Chunk overlap cannot be negative"
            )

        if chunk_overlap >= chunk_size:
            raise ValueError(
                "Overlap must be smaller than chunk size"
            )

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_document(self, document):

        text = document.get("content", "")

        metadata = document.get(
            "metadata", {}
        )

        words = text.split()

        chunks = []

        start = 0

        while start < len(words):

            end = min(
                start + self.chunk_size,
                len(words)
            )

            chunk_text = " ".join(
                words[start:end]
            )

            chunk_number = len(chunks)

            chunks.append({
                "content": chunk_text,
                "metadata": {
                    **metadata,
                    "chunk_id": chunk_number,
                    "chunk_start": start,
                    "chunk_end": end
                }
            })

            if end == len(words):
                break

            start = end - self.chunk_overlap

        return chunks

    def chunk_documents(self, documents):

        all_chunks = []

        for document in documents:

            all_chunks.extend(
                self.chunk_document(document)
            )

        return all_chunks