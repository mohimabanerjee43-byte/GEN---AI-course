import sys
import importlib
from pathlib import Path

import pytest

# Add src directory to Python path
SRC_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SRC_DIR))

# Task 4 modules
MODULES = [
    "task4_rag_knowledge_assistant",
    "task4_rag_knowledge_assistant.access_filter",
    "task4_rag_knowledge_assistant.citation_generator",
    "task4_rag_knowledge_assistant.document_chunker",
    "task4_rag_knowledge_assistant.document_loader",
    "task4_rag_knowledge_assistant.embedding_service",
    "task4_rag_knowledge_assistant.grounding_checker",
    "task4_rag_knowledge_assistant.metadata_manager",
    "task4_rag_knowledge_assistant.policy_resolver",
    "task4_rag_knowledge_assistant.retriever",
    "task4_rag_knowledge_assistant.vector_store",
]


@pytest.mark.parametrize("module_name", MODULES)
def test_module_import(module_name):
    """Check that every Task 4 module imports successfully."""
    module = importlib.import_module(module_name)
    assert module is not None


def test_task4_folder_exists():
    """Check Task 4 folder exists."""
    folder = SRC_DIR / "task4_rag_knowledge_assistant"
    assert folder.exists()


def test_task4_files_exist():
    """Check all implementation files exist."""
    folder = SRC_DIR / "task4_rag_knowledge_assistant"

    files = [
        "__init__.py",
        "access_filter.py",
        "citation_generator.py",
        "document_chunker.py",
        "document_loader.py",
        "embedding_service.py",
        "grounding_checker.py",
        "metadata_manager.py",
        "policy_resolver.py",
        "retriever.py",
        "vector_store.py",
    ]

    for filename in files:
        assert (folder / filename).exists(), (
            f"Missing file: {filename}"
        )
import numpy as np
import pytest
from pathlib import Path

from src.task4_rag_knowledge_assistant.access_filter import AccessFilter
from src.task4_rag_knowledge_assistant.citation_generator import CitationGenerator
from src.task4_rag_knowledge_assistant.document_chunker import DocumentChunker
from src.task4_rag_knowledge_assistant.document_loader import DocumentLoader
from src.task4_rag_knowledge_assistant.embedding_service import EmbeddingService
from src.task4_rag_knowledge_assistant.grounding_checker import GroundingChecker
from src.task4_rag_knowledge_assistant.metadata_manager import MetadataManager
from src.task4_rag_knowledge_assistant.policy_resolver import PolicyResolver
from src.task4_rag_knowledge_assistant.retriever import Retriever
from src.task4_rag_knowledge_assistant.vector_store import VectorStore


# ACCESS FILTER TESTS

def test_access_public_document():
    document = {"content": "Public information", "metadata": {"is_public": True}}
    assert AccessFilter().check_access(document) is True


def test_access_private_document_denied():
    document = {
        "content": "Private",
        "metadata": {"is_public": False, "owner": "user1"}
    }
    assert AccessFilter().check_access(document, {"user_id": "user2"}) is False


def test_access_private_document_owner_allowed():
    document = {
        "content": "Private",
        "metadata": {"is_public": False, "owner": "user1"}
    }
    assert AccessFilter().check_access(document, {"user_id": "user1"}) is True


def test_access_role_allowed():
    document = {
        "content": "Admin information",
        "metadata": {"allowed_roles": ["admin"]}
    }
    assert AccessFilter().check_access(document, {"role": "admin"}) is True


def test_access_role_denied():
    document = {
        "content": "Admin information",
        "metadata": {"allowed_roles": ["admin"]}
    }
    assert AccessFilter().check_access(document, {"role": "guest"}) is False


# CITATION GENERATOR TESTS

def test_generate_citations():
    documents = [{
        "content": "Python is a programming language",
        "metadata": {
            "filename": "python.txt",
            "source": "python.txt",
            "page": 1
        }
    }]

    citations = CitationGenerator().generate_citations(documents)

    assert len(citations) == 1
    assert citations[0]["filename"] == "python.txt"
    assert citations[0]["reference"] == "[1]"


def test_format_citations():
    citations = [{
        "citation_id": 1,
        "filename": "guide.pdf",
        "page": 3
    }]

    result = CitationGenerator().format_citations(citations)

    assert "guide.pdf" in result
    assert "Page 3" in result


def test_add_citations_to_answer():
    documents = [{
        "metadata": {"filename": "guide.txt"}
    }]

    result = CitationGenerator().add_citations(
        "Python is useful.", documents
    )

    assert "Python is useful." in result
    assert "Sources:" in result
    assert "guide.txt" in result


def test_citations_without_documents():
    result = CitationGenerator().add_citations("Answer", [])

    assert result == "Answer"


# DOCUMENT CHUNKER TESTS

def test_document_chunking():
    chunker = DocumentChunker(chunk_size=4, chunk_overlap=1)

    document = {
        "content": "one two three four five six seven eight nine",
        "metadata": {"filename": "test.txt"}
    }

    chunks = chunker.chunk_document(document)

    assert len(chunks) == 3
    assert chunks[0]["content"] == "one two three four"
    assert chunks[1]["content"] == "four five six seven"
    assert chunks[0]["metadata"]["filename"] == "test.txt"


def test_chunk_metadata():
    chunker = DocumentChunker(chunk_size=3, chunk_overlap=0)

    chunks = chunker.chunk_document({
        "content": "one two three four",
        "metadata": {"source": "test.txt"}
    })

    assert chunks[0]["metadata"]["chunk_id"] == 0
    assert chunks[1]["metadata"]["chunk_id"] == 1


def test_empty_document_chunking():
    chunks = DocumentChunker().chunk_document({"content": ""})

    assert chunks == []


def test_invalid_chunk_size():
    with pytest.raises(ValueError):
        DocumentChunker(chunk_size=0)


def test_invalid_chunk_overlap():
    with pytest.raises(ValueError):
        DocumentChunker(chunk_size=10, chunk_overlap=10)


# DOCUMENT LOADER TESTS

def test_load_text_document(tmp_path):
    file_path = tmp_path / "test.txt"
    file_path.write_text("Python is useful.", encoding="utf-8")

    documents = DocumentLoader().load_document(file_path)

    assert len(documents) == 1
    assert documents[0]["content"] == "Python is useful."
    assert documents[0]["metadata"]["filename"] == "test.txt"


def test_load_markdown_document(tmp_path):
    file_path = tmp_path / "guide.md"
    file_path.write_text("# Python Guide", encoding="utf-8")

    documents = DocumentLoader().load_document(file_path)

    assert documents[0]["content"] == "# Python Guide"


def test_loader_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        DocumentLoader().load_document(tmp_path / "missing.txt")


def test_loader_unsupported_file(tmp_path):
    file_path = tmp_path / "test.docx"
    file_path.write_text("Example", encoding="utf-8")

    with pytest.raises(ValueError):
        DocumentLoader().load_document(file_path)


def test_load_pdf_document(tmp_path):
    from pypdf import PdfWriter

    file_path = tmp_path / "blank.pdf"

    writer = PdfWriter()
    writer.add_blank_page(width=72, height=72)

    with open(file_path, "wb") as file:
        writer.write(file)

    documents = DocumentLoader().load_document(file_path)

    assert len(documents) == 1
    assert documents[0]["metadata"]["page"] == 1
    assert documents[0]["metadata"]["file_type"] == ".pdf"


# EMBEDDING SERVICE TESTS

def test_embedding_service(monkeypatch):
    import sys
    import types

    class FakeModel:
        def encode(self, texts, **kwargs):
            return np.ones((len(texts), 3), dtype="float32")

        def get_sentence_embedding_dimension(self):
            return 3

    fake_module = types.ModuleType("sentence_transformers")
    fake_module.SentenceTransformer = lambda name: FakeModel()

    monkeypatch.setitem(sys.modules, "sentence_transformers", fake_module)

    service = EmbeddingService()

    result = service.embed_documents([
        {"content": "Python"},
        {"content": "Machine learning"}
    ])

    assert result.shape == (2, 3)
    assert service.get_dimension() == 3
    assert service.embed_query("Python").shape == (3,)


def test_empty_embedding_documents(monkeypatch):
    import sys
    import types

    class FakeModel:
        def encode(self, texts, **kwargs):
            return np.ones((len(texts), 3), dtype="float32")

    fake_module = types.ModuleType("sentence_transformers")
    fake_module.SentenceTransformer = lambda name: FakeModel()

    monkeypatch.setitem(sys.modules, "sentence_transformers", fake_module)

    service = EmbeddingService()

    assert service.embed_documents([]) == []


# GROUNDING CHECKER TESTS

def test_grounding_with_matching_context():
    checker = GroundingChecker(minimum_overlap=0.10)

    documents = [{"content": "Python is a programming language"}]

    result = checker.check_grounding(
        "Python is a programming language",
        documents
    )

    assert result["grounded"] is True
    assert result["confidence"] > 0


def test_grounding_without_documents():
    result = GroundingChecker().check_grounding("Some answer", [])

    assert result["grounded"] is False
    assert result["confidence"] == 0.0


def test_grounding_with_unrelated_answer():
    checker = GroundingChecker(minimum_overlap=0.80)

    result = checker.check_grounding(
        "Completely unrelated astronomy information",
        [{"content": "Python programming and machine learning"}]
    )

    assert result["grounded"] is False


# METADATA MANAGER TESTS

def test_create_metadata():
    manager = MetadataManager()

    metadata = manager.create_metadata(
        source="guide.txt",
        filename="guide.txt"
    )

    assert metadata["source"] == "guide.txt"
    assert metadata["filename"] == "guide.txt"
    assert "created_at" in metadata


def test_update_metadata():
    manager = MetadataManager()

    updated = manager.update_metadata(
        {"source": "guide.txt"},
        {"owner": "user1"}
    )

    assert updated["owner"] == "user1"
    assert "updated_at" in updated


def test_validate_metadata():
    result = MetadataManager().validate_metadata({
        "source": "guide.txt",
        "filename": "guide.txt"
    })

    assert result["valid"] is True


def test_invalid_metadata():
    result = MetadataManager().validate_metadata({})

    assert result["valid"] is False
    assert len(result["errors"]) == 2


# POLICY RESOLVER TESTS

def test_default_policy():
    policy = PolicyResolver().get_policy()

    assert policy["allow_public_documents"] is True
    assert policy["allow_private_documents"] is False
    assert policy["maximum_results"] == 5


def test_public_document_policy():
    resolver = PolicyResolver()

    document = {"metadata": {"is_public": True}}

    assert resolver.resolve_access(document) is True


def test_private_document_policy_denied():
    resolver = PolicyResolver()

    document = {"metadata": {"is_public": False}}

    assert resolver.resolve_access(document) is False


def test_private_document_owner_policy():
    resolver = PolicyResolver({
        "allow_private_documents": True
    })

    document = {
        "metadata": {
            "is_public": False,
            "owner": "user1"
        }
    }

    assert resolver.resolve_access(
        document, {"user_id": "user1"}
    ) is True


def test_update_policy():
    resolver = PolicyResolver()

    updated = resolver.update_policy({
        "maximum_results": 10
    })

    assert updated["maximum_results"] == 10


# RETRIEVER TESTS

class FakeEmbeddingService:
    def embed_query(self, query):
        return np.array([1.0, 0.0, 0.0], dtype="float32")


class FakeVectorStore:
    def __init__(self, documents):
        self.documents = documents

    def similarity_search(self, embedding, k=5):
        return self.documents[:k]


def test_retriever_returns_public_documents():
    documents = [
        {
            "content": "Python guide",
            "metadata": {"is_public": True}
        }
    ]

    retriever = Retriever(
        FakeEmbeddingService(),
        FakeVectorStore(documents)
    )

    result = retriever.retrieve("Python")

    assert len(result) == 1
    assert result[0]["content"] == "Python guide"


def test_retriever_rejects_empty_query():
    retriever = Retriever(
        FakeEmbeddingService(),
        FakeVectorStore([])
    )

    assert retriever.retrieve("") == []


def test_retriever_filters_private_documents():
    documents = [
        {
            "content": "Private guide",
            "metadata": {
                "is_public": False,
                "owner": "user1"
            }
        }
    ]

    retriever = Retriever(
        FakeEmbeddingService(),
        FakeVectorStore(documents)
    )

    result = retriever.retrieve(
        "guide",
        user_context={"user_id": "user2"}
    )

    assert result == []


# VECTOR STORE TESTS

def test_vector_store_add_and_search():
    store = VectorStore(dimension=3)

    documents = [
        {"content": "Python guide", "metadata": {"is_public": True}},
        {"content": "AI guide", "metadata": {"is_public": True}}
    ]

    embeddings = np.array([
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0]
    ], dtype="float32")

    store.add_documents(documents, embeddings)

    results = store.similarity_search(
        np.array([1.0, 0.0, 0.0]),
        k=1
    )

    assert len(results) == 1
    assert results[0]["content"] == "Python guide"
    assert "score" in results[0]


def test_vector_store_empty_search():
    store = VectorStore(dimension=3)

    assert store.similarity_search(
        np.array([1.0, 0.0, 0.0])
    ) == []


def test_vector_store_rejects_count_mismatch():
    store = VectorStore(dimension=3)

    with pytest.raises(ValueError):
        store.add_documents(
            [{"content": "Python"}],
            np.array([], dtype="float32")
        )


def test_vector_store_rejects_wrong_dimension():
    store = VectorStore(dimension=3)

    with pytest.raises(ValueError):
        store.add_documents(
            [{"content": "Python"}],
            np.array([[1.0, 0.0]], dtype="float32")
        )


def test_vector_store_save_and_load(tmp_path):
    store = VectorStore(dimension=3)

    documents = [{
        "content": "Python guide",
        "metadata": {"filename": "python.txt"}
    }]

    embeddings = np.array([[1.0, 0.0, 0.0]], dtype="float32")

    store.add_documents(documents, embeddings)
    store.save(str(tmp_path))

    loaded_store = VectorStore(dimension=3)
    loaded_store.load(str(tmp_path))

    assert len(loaded_store.documents) == 1
    assert loaded_store.documents[0]["content"] == "Python guide"


def test_vector_store_load_missing_index(tmp_path):
    store = VectorStore(dimension=3)

    with pytest.raises(FileNotFoundError):
        store.load(str(tmp_path))