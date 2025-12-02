import reflex as rx
from app.states.repository_state import RepositoryState, Document
from app.states.semantic_state import ModelCache
import numpy as np
import logging
from typing import Any


class SearchResult(rx.Base):
    id: str
    title: str
    author: str
    year: str
    abstract: str
    score: int
    entities: dict[str, list[str]]


class SearchState(rx.State):
    query: str = ""
    results: list[SearchResult] = []
    is_searching: bool = False
    filter_year_start: int = 1900
    filter_year_end: int = 2025
    filter_author: str = ""

    @rx.event
    def set_query(self, val: str):
        self.query = val

    @rx.event
    def set_filter_author(self, val: str):
        self.filter_author = val

    @rx.event(background=True)
    async def semantic_search(self):
        if not self.query.strip():
            return
        async with self:
            self.is_searching = True
            self.results = []
        try:
            import torch
            import faiss

            tokenizer, model = ModelCache.get_model()
            index = ModelCache.get_index()
            inputs = tokenizer(
                self.query,
                return_tensors="pt",
                padding=True,
                truncation=True,
                max_length=512,
            )
            with torch.no_grad():
                outputs = model(**inputs)
            cls_embedding = outputs.last_hidden_state[:, 0, :].numpy()
            faiss.normalize_L2(cls_embedding)
            k = 10
            if index.ntotal > 0:
                D, I = index.search(cls_embedding, k)
                found_docs = []
                async with self:
                    repo = await self.get_state(RepositoryState)
                    current_docs = repo.documents
                for i in range(len(I[0])):
                    idx = I[0][i]
                    dist = D[0][i]
                    if idx == -1:
                        continue
                    doc_id = ModelCache.doc_map.get(idx)
                    if doc_id:
                        doc = next((d for d in current_docs if d["id"] == doc_id), None)
                        if doc:
                            try:
                                doc_year = int(doc["year"])
                                if (
                                    doc_year < self.filter_year_start
                                    or doc_year > self.filter_year_end
                                ):
                                    continue
                            except ValueError as e:
                                logging.exception(
                                    f"Invalid year format for doc {doc['id']}: {e}"
                                )
                            if (
                                self.filter_author
                                and self.filter_author.lower()
                                not in doc["author"].lower()
                            ):
                                continue
                            score = int(max(0, 100 - dist * 50))
                            found_docs.append(
                                SearchResult(
                                    id=doc["id"],
                                    title=doc["title"],
                                    author=doc["author"],
                                    year=doc["year"],
                                    abstract=doc["abstract"],
                                    score=score,
                                    entities=doc["entities"],
                                )
                            )
                async with self:
                    self.results = found_docs
                    self.is_searching = False
            else:
                async with self:
                    self.is_searching = False
                    yield rx.toast.info("Index is empty.")
        except Exception as e:
            logging.exception(f"Search failed: {e}")
            async with self:
                self.is_searching = False
                yield rx.toast.error("Search failed.")