import reflex as rx
import asyncio
import logging
import json
import pickle
import numpy as np
from pathlib import Path
from typing import Any, Optional
from app.states.repository_state import RepositoryState


class ModelCache:
    tokenizer = None
    model = None
    ner_pipeline = None
    faiss_index = None
    doc_map: dict[int, str] = {}

    @classmethod
    def get_model(cls):
        import torch
        from transformers import AutoTokenizer, AutoModel

        if cls.tokenizer is None or cls.model is None:
            print("Loading BERTimbau model...")
            cls.tokenizer = AutoTokenizer.from_pretrained(
                "neuralmind/bert-base-portuguese-cased"
            )
            cls.model = AutoModel.from_pretrained(
                "neuralmind/bert-base-portuguese-cased"
            )
            print("BERTimbau loaded successfully.")
        return (cls.tokenizer, cls.model)

    @classmethod
    def get_ner_pipeline(cls):
        from transformers import pipeline

        if cls.ner_pipeline is None:
            print("Loading NER pipeline...")
            cls.ner_pipeline = pipeline(
                "ner",
                model="pierreguillou/bert-base-cased-pt-lenerbr",
                aggregation_strategy="simple",
            )
            print("NER pipeline loaded.")
        return cls.ner_pipeline

    @classmethod
    def get_index(cls, dim=768):
        import faiss

        upload_dir = rx.get_upload_dir()
        index_path = upload_dir / "faiss_store.index"
        map_path = upload_dir / "faiss_map.json"
        if cls.faiss_index is None:
            if index_path.exists():
                try:
                    print(f"Loading FAISS index from {index_path}")
                    cls.faiss_index = faiss.read_index(index_path)
                    if map_path.exists():
                        with open(map_path, "r") as f:
                            loaded_map = json.load(f)
                            cls.doc_map = {int(k): v for k, v in loaded_map.items()}
                except Exception as e:
                    logging.exception(f"Failed to load index: {e}")
                    cls.faiss_index = faiss.IndexFlatL2(dim)
            else:
                print("Creating new FAISS index")
                cls.faiss_index = faiss.IndexFlatL2(dim)
        return cls.faiss_index

    @classmethod
    def save_index(cls):
        import faiss

        if cls.faiss_index:
            upload_dir = rx.get_upload_dir()
            upload_dir.mkdir(parents=True, exist_ok=True)
            index_path = upload_dir / "faiss_store.index"
            map_path = upload_dir / "faiss_map.json"
            faiss.write_index(cls.faiss_index, index_path)
            with open(map_path, "w") as f:
                json.dump(cls.doc_map, f)


class SemanticIndexingState(rx.State):
    is_loading_model: bool = False
    processing_progress: int = 0
    total_vectors: int = 0
    index_size_mb: float = 0.0

    def _update_stats(self):
        index = ModelCache.faiss_index
        if index:
            self.total_vectors = index.ntotal
            self.index_size_mb = round(self.total_vectors * 768 * 4 / (1024 * 1024), 2)

    @rx.event(background=True)
    async def generate_embedding(self, doc_id: str):
        async with self:
            self.is_loading_model = True
            repo = await self.get_state(RepositoryState)
            for doc in repo.documents:
                if doc["id"] == doc_id:
                    doc["embedding_status"] = "processing"
                    break
        try:
            import torch
            from transformers import AutoTokenizer, AutoModel
            import faiss
        except ImportError as e:
            logging.exception(f"Required libraries not found: {e}")
            async with self:
                repo = await self.get_state(RepositoryState)
                for doc in repo.documents:
                    if doc["id"] == doc_id:
                        doc["embedding_status"] = "failed"
                        break
                yield rx.toast.error("Semantic libraries (Torch/Transformers) missing.")
            return
        try:
            tokenizer, model = ModelCache.get_model()
            index = ModelCache.get_index()
            doc_text = ""
            async with self:
                repo = await self.get_state(RepositoryState)
                for doc in repo.documents:
                    if doc["id"] == doc_id:
                        doc_text = doc["extracted_text"]
                        break
            if not doc_text:
                raise ValueError("No extracted text found for document.")
            chunk_size = 512
            overlap = 50
            text_chunks = []
            start = 0
            chars_per_chunk = 2000
            while start < len(doc_text):
                end = min(start + chars_per_chunk, len(doc_text))
                chunk = doc_text[start:end]
                text_chunks.append(chunk)
                start += chars_per_chunk - 100
            total_chunks = len(text_chunks)
            vectors_added = 0
            for i, chunk in enumerate(text_chunks):
                inputs = tokenizer(
                    chunk,
                    return_tensors="pt",
                    padding=True,
                    truncation=True,
                    max_length=512,
                )
                with torch.no_grad():
                    outputs = model(**inputs)
                cls_embedding = outputs.last_hidden_state[:, 0, :].numpy()
                faiss.normalize_L2(cls_embedding)
                index.add(cls_embedding)
                vector_id = index.ntotal - 1
                ModelCache.doc_map[vector_id] = doc_id
                vectors_added += 1
                if i % 5 == 0 or i == total_chunks - 1:
                    progress_percent = int((i + 1) / total_chunks * 100)
                    async with self:
                        self.processing_progress = progress_percent
            ModelCache.save_index()
            async with self:
                repo = await self.get_state(RepositoryState)
                for doc in repo.documents:
                    if doc["id"] == doc_id:
                        doc["embedding_status"] = "completed"
                        doc["vector_count"] = vectors_added
                        break
                self.is_loading_model = False
                self.processing_progress = 0
                self._update_stats()
                yield rx.toast.success(f"Indexed {vectors_added} vectors for document.")
        except Exception as e:
            logging.exception(f"Embedding generation failed: {e}")
            async with self:
                repo = await self.get_state(RepositoryState)
                for doc in repo.documents:
                    if doc["id"] == doc_id:
                        doc["embedding_status"] = "failed"
                        break
                self.is_loading_model = False
                yield rx.toast.error(f"Indexing failed: {str(e)}")

    @rx.event
    def on_load(self):
        """Initialize stats on load"""
        try:
            upload_dir = rx.get_upload_dir()
            index_path = upload_dir / "faiss_store.index"
            if index_path.exists():
                pass
            self._update_stats()
        except Exception as e:
            logging.exception(f"Error in on_load: {e}")