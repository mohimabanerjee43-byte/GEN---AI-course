class CitationGenerator:

    def generate_citations(self, documents):

        citations = []

        for index, document in enumerate(
            documents,
            start=1
        ):

            metadata = document.get(
                "metadata", {}
            )

            citations.append({
                "citation_id": index,
                "source": metadata.get(
                    "source", "Unknown source"
                ),
                "filename": metadata.get(
                    "filename", "Unknown"
                ),
                "page": metadata.get("page"),
                "chunk_id": metadata.get(
                    "chunk_id"
                ),
                "reference": f"[{index}]"
            })

        return citations

    def format_citations(self, citations):

        references = []

        for citation in citations:

            reference = (
                f"[{citation['citation_id']}] "
                f"{citation['filename']}"
            )

            if citation.get("page"):
                reference += (
                    f", Page {citation['page']}"
                )

            references.append(reference)

        return "\n".join(references)

    def add_citations(
        self,
        answer,
        documents
    ):

        citations = self.generate_citations(
            documents
        )

        if not citations:
            return answer

        references = self.format_citations(
            citations
        )

        return (
            f"{answer}\n\n"
            f"Sources:\n{references}"
        )