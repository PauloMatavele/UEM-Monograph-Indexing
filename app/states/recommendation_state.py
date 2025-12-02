import reflex as rx
from app.states.repository_state import RepositoryState, Document
from app.states.semantic_state import ModelCache
import numpy as np
import logging


class RecommendationState(rx.State):
    recommendations: list[dict[str, str | int]] = []
    is_loading: bool = False

    @rx.event(background=True)
    async def get_recommendations(self, doc_id: str):
        async with self:
            self.is_loading = True
            self.recommendations = []
        try:
            index = ModelCache.get_index()
            vector_id = -1
            for vid, did in ModelCache.doc_map.items():
                if did == doc_id:
                    vector_id = vid
                    break
            if vector_id == -1:
                async with self:
                    self.is_loading = False
                    return
            try:
                vec = index.reconstruct(vector_id)
                query_vector = np.array([vec]).astype("float32")
                D, I = index.search(query_vector, 6)
                similar_docs = []
                async with self:
                    repo = await self.get_state(RepositoryState)
                    current_docs = repo.documents
                for i in range(len(I[0])):
                    idx = I[0][i]
                    dist = D[0][i]
                    if idx == -1 or idx == vector_id:
                        continue
                    sim_doc_id = ModelCache.doc_map.get(idx)
                    if sim_doc_id:
                        doc_details = next(
                            (d for d in current_docs if d["id"] == sim_doc_id), None
                        )
                        if doc_details:
                            similarity = max(0, 100 - dist * 5)
                            similar_docs.append(
                                {
                                    "id": doc_details["id"],
                                    "title": doc_details["title"],
                                    "author": doc_details["author"],
                                    "year": doc_details["year"],
                                    "score": int(similarity),
                                }
                            )
                async with self:
                    self.recommendations = similar_docs
                    self.is_loading = False
            except Exception as e:
                logging.exception(f"Error reconstructing/searching: {e}")
                async with self:
                    self.is_loading = False
        except Exception as e:
            logging.exception(f"Recommendation failed: {e}")
            async with self:
                self.is_loading = False