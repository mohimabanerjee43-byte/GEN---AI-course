class EmbeddingService:

    def __init__(
        self,
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    ):

        try:
            from sentence_transformers import SentenceTransformer

        except ImportError:
            raise ImportError(
                "Install sentence-transformers"
            )

        self.model = SentenceTransformer(
            model_name
        )

    def embed_documents(self, documents):

        texts = [
            document["content"]
            for document in documents
        ]

        if not texts:
            return []

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        return embeddings

    def embed_query(self, query):

        embedding = self.model.encode(
            [query],
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        return embedding[0]

    def get_dimension(self):

        return self.model.get_sentence_embedding_dimension()