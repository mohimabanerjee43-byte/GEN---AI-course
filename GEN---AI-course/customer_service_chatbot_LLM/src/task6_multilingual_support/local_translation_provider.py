"""Offline English and Indian-language translation provider."""

import os
import sys
from huggingface_hub import snapshot_download


class LocalMarianTranslationProvider:

    SUPPORTED_LANGUAGES = {
        "en", "hi", "ta", "bn", "te",
        "ml", "gu", "pa", "kn", "mr", "as", "or"
    }

    def __init__(self):
        self._translator = None

    def _load_model(self):
        if self._translator is not None:
            return

        model_path = snapshot_download(
            repo_id="sulabhkatiyar/indic-translate-mini",
            local_files_only=True
        )

        code_path = os.path.join(model_path, "code")

        if code_path not in sys.path:
            sys.path.insert(0, code_path)

        from itm.infer import Translator

        self._translator = Translator.load(
            os.path.join(model_path, "fp32"),
            os.path.join(model_path, "tokenizer"),
            threads=1
        )

    def __call__(self, text, source_language, target_language):
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Text cannot be empty.")

        if source_language not in self.SUPPORTED_LANGUAGES:
            raise ValueError("Unsupported source language.")

        if target_language not in self.SUPPORTED_LANGUAGES:
            raise ValueError("Unsupported target language.")

        if source_language != "en" and target_language != "en":
            raise ValueError(
                "Direct translation between Indian languages "
                "is not supported."
            )

        self._load_model()

        result = self._translator.translate(
            text,
            src=source_language,
            tgt=target_language
        )

        if not isinstance(result, str) or not result.strip():
            raise ValueError("Translation returned an empty result.")

        return result.strip()