from .access_filter import AccessFilter
from .policy_resolver import PolicyResolver


class Retriever:

    def __init__(
        self,
        embedding_service,
        vector_store,
        access_filter=None,
        policy_resolver=None
    ):

        self.embedding_service = embedding_service

        self.vector_store = vector_store

        self.access_filter = (
            access_filter or AccessFilter()
        )

        self.policy_resolver = (
            policy_resolver or PolicyResolver()
        )

    def retrieve(
        self,
        query,
        k=5,
        user_context=None
    ):

        if not query or not query.strip():
            return []

        query_embedding = (
            self.embedding_service.embed_query(
                query
            )
        )

        results = self.vector_store.similarity_search(
            query_embedding,
            k=max(k * 5, k)
        )

        filtered_results = []

        for result in results:

            if not self.access_filter.check_access(
                result,
                user_context
            ):
                continue

            if not self.policy_resolver.resolve_access(
                result,
                user_context
            ):
                continue

            filtered_results.append(result)

            if len(filtered_results) >= min(
                k,
                self.policy_resolver.get_policy()[
                    "maximum_results"
                ]
            ):
                break

        return filtered_results