import os
import requests
import pandas as pd

from dotenv import load_dotenv
from langchain.schema import Document
from langchain.vectorstores import FAISS
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.chains import RetrievalQA
from langchain.llms.base import LLM
from typing import Optional, List, Any

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

MODEL_NAME = "gemini-3.5-flash-lite"
DATA_PATH = "dataset/dataset.csv"
VECTOR_DB_PATH = "storage/faiss_index"


class GeminiLLM(LLM):

    model_name: str = MODEL_NAME

    @property
    def _llm_type(self) -> str:
        return "gemini-custom"

    def _call(
        self,
        prompt: str,
        stop: Optional[List[str]] = None,
        **kwargs: Any
    ) -> str:

        if not GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY missing in .env")

        url = (
            "https://generativelanguage.googleapis.com/v1beta/"
            f"models/{self.model_name}:generateContent"
        )

        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": GOOGLE_API_KEY
        }

        data = {
            "contents": [
                {
                    "parts": [{"text": prompt}]
                }
            ],
            "generationConfig": {
                "temperature": 0.3,
                "maxOutputTokens": 1024
            }
        }

        response = requests.post(
            url,
            headers=headers,
            json=data,
            timeout=60
        )

        response.raise_for_status()

        result = response.json()

        try:
            answer = result["candidates"][0]["content"]["parts"][0]["text"]
            return answer
        except (KeyError, IndexError):
            raise ValueError(
                "Gemini returned no text. Check the API response."
            )


def create_vector_db():

    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    df = pd.read_csv(
    DATA_PATH,
    encoding="cp1252",
    encoding_errors="replace"
)

    documents = []

    for _, row in df.iterrows():

        question = str(row.get("prompt", "")).strip()
        answer = str(row.get("response", "")).strip()

        if question and answer and question.lower() != "nan":
            documents.append(
                Document(
                    page_content=f"Question: {question}\nAnswer: {answer}",
                    metadata={"question": question}
                )
            )

    if not documents:
        raise ValueError("No valid documents found in dataset.csv")

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vector_db = FAISS.from_documents(documents, embeddings)

    os.makedirs("storage", exist_ok=True)

    vector_db.save_local(VECTOR_DB_PATH)

    print("Knowledge base created successfully!")


def get_qa_chain():

    if not os.path.exists(VECTOR_DB_PATH):
        raise FileNotFoundError("Knowledge base not found.")

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    try:
        vector_db = FAISS.load_local(
            VECTOR_DB_PATH,
            embeddings,
            allow_dangerous_deserialization=True
        )
    except TypeError:
        vector_db = FAISS.load_local(
            VECTOR_DB_PATH,
            embeddings
        )

    llm = GeminiLLM()

    prompt_template = """
You are a professional customer service assistant.

Answer the customer's question using ONLY the FAQ information
provided in the context.

Rules:
1. Do not start answers with greetings such as Hello or Hi.
2. Answer the question directly.
3. Do not invent or assume information.
4. Do not add details that are not supported by the FAQ.
5. Use simple, friendly and professional language.
6. If the answer is not available in the context, politely
   explain that the FAQ does not contain that information.
7. If multiple FAQ entries are relevant, combine their
   information without changing their meaning.
8. Keep answers concise and informative.

FAQ INFORMATION:
{context}

CUSTOMER QUESTION:
{question}

ANSWER:
"""

    from langchain.prompts import PromptTemplate

    PROMPT = PromptTemplate(
        template=prompt_template,
        input_variables=["context", "question"]
    )

    chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=vector_db.as_retriever(
            search_kwargs={"k": 5}
        ),
        return_source_documents=True,
        chain_type_kwargs={"prompt": PROMPT}
    )

    return chain