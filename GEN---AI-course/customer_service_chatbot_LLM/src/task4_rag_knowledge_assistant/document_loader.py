from pathlib import Path


class DocumentLoader:

    SUPPORTED_EXTENSIONS = [
        ".txt",
        ".md",
        ".pdf"
    ]

    def load_document(self, file_path):

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"File not found: {file_path}"
            )

        extension = path.suffix.lower()

        if extension not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported file type: {extension}"
            )

        if extension == ".pdf":
            return self._load_pdf(path)

        return self._load_text(path)

    def _load_text(self, path):

        with open(
            path,
            "r",
            encoding="utf-8"
        ) as file:

            content = file.read()

        return [{
            "content": content,
            "metadata": {
                "source": str(path),
                "filename": path.name,
                "file_type": path.suffix
            }
        }]

    def _load_pdf(self, path):

        try:
            from pypdf import PdfReader

        except ImportError:
            raise ImportError(
                "Install pypdf using pip install pypdf"
            )

        reader = PdfReader(str(path))

        documents = []

        for page_number, page in enumerate(
            reader.pages,
            start=1
        ):

            content = page.extract_text() or ""

            documents.append({
                "content": content,
                "metadata": {
                    "source": str(path),
                    "filename": path.name,
                    "page": page_number,
                    "file_type": ".pdf"
                }
            })

        return documents

    def load_directory(self, directory):

        directory = Path(directory)

        if not directory.is_dir():
            raise NotADirectoryError(
                str(directory)
            )

        documents = []

        for path in directory.rglob("*"):

            if path.is_file():

                if path.suffix.lower() in self.SUPPORTED_EXTENSIONS:

                    documents.extend(
                        self.load_document(path)
                    )

        return documents