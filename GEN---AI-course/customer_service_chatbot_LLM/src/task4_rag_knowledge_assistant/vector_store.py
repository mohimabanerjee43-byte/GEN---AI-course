import os
import json
import numpy as np


class VectorStore:

    def __init__(self, dimension=384):

        try:
            import faiss

        except ImportError:
            raise ImportError(
                "Install faiss-cpu using pip install faiss-cpu"
            )

        self.faiss = faiss

        self.dimension = dimension

        self.index = faiss.IndexFlatIP(
            dimension
        )

        self.documents = []

    def add_documents(
        self,
        documents,
        embeddings
    ):

        if len(documents) != len(embeddings):
            raise ValueError(
                "Documents and embeddings count must match"
            )

        if not documents:
            return

        embeddings = np.asarray(
            embeddings,
            dtype="float32"
        )

        if embeddings.ndim != 2:
            raise ValueError(
                "Embeddings must be a 2D array"
            )

        if embeddings.shape[1] != self.dimension:
            raise ValueError(
                "Embedding dimension mismatch"
            )

        if not np.isfinite(embeddings).all():
            raise ValueError(
                "Embeddings contain invalid values"
            )

        embeddings = embeddings.copy()

        self.faiss.normalize_L2(
            embeddings
        )

        self.index.add(embeddings)

        self.documents.extend(
            documents
        )

    def similarity_search(
        self,
        query_embedding,
        k=5
    ):

        if self.index.ntotal == 0:
            return []

        query = np.asarray(
            [query_embedding],
            dtype="float32"
        )

        if query.shape[1] != self.dimension:
            raise ValueError(
                "Query embedding dimension mismatch"
            )

        self.faiss.normalize_L2(query)

        k = min(
            k,
            self.index.ntotal
        )

        scores, indices = self.index.search(
            query,
            k
        )

        results = []

        for score, index in zip(
            scores[0],
            indices[0]
        ):

            if index < 0:
                continue

            document = self.documents[index].copy()

            document["score"] = float(
                score
            )

            results.append(document)

        return results

    def save(self, directory):

        os.makedirs(
            directory,
            exist_ok=True
        )

        index_path = os.path.join(
            directory,
            "faiss.index"
        )

        metadata_path = os.path.join(
            directory,
            "documents.json"
        )

        self.faiss.write_index(
            self.index,
            index_path
        )

        with open(
            metadata_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                self.documents,
                file,
                ensure_ascii=False,
                indent=4
            )

    def load(self, directory):

        index_path = os.path.join(
            directory,
            "faiss.index"
        )

        metadata_path = os.path.join(
            directory,
            "documents.json"
        )

        if not os.path.exists(index_path):
            raise FileNotFoundError(index_path)

        if not os.path.exists(metadata_path):
            raise FileNotFoundError(metadata_path)

        self.index = self.faiss.read_index(
            index_path
        )

        with open(
            metadata_path,
            "r",
            encoding="utf-8"
        ) as file:

            self.documents = json.load(file)

        self.dimension = self.index.d

        if self.index.ntotal != len(self.documents):
            raise ValueError(
                "FAISS index and document metadata are inconsistent"
            )

        return self