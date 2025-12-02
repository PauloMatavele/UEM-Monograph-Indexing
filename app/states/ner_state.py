import reflex as rx
from app.states.repository_state import RepositoryState
from app.states.semantic_state import ModelCache
import logging
from collections import Counter
import re


class NERState(rx.State):
    is_extracting: bool = False

    @rx.event(background=True)
    async def extract_metadata(self, doc_id: str):
        async with self:
            self.is_extracting = True
            repo = await self.get_state(RepositoryState)
            doc_text = ""
            for doc in repo.documents:
                if doc["id"] == doc_id:
                    doc_text = doc["extracted_text"]
                    break
        if not doc_text:
            async with self:
                self.is_extracting = False
            return
        try:
            ner_pipe = ModelCache.get_ner_pipeline()
            entities_raw = ner_pipe(doc_text[:2000])
            entities = {"PER": [], "ORG": [], "LOC": []}
            seen = set()
            for ent in entities_raw:
                entity_group = ent.get("entity_group")
                word = ent.get("word").strip()
                if (
                    entity_group in entities
                    and word.lower() not in seen
                    and (len(word) > 2)
                ):
                    entities[entity_group].append(word)
                    seen.add(word.lower())
            stop_words = {
                "de",
                "a",
                "o",
                "que",
                "e",
                "do",
                "da",
                "em",
                "um",
                "para",
                "com",
                "nao",
                "uma",
                "os",
                "no",
                "se",
                "na",
                "por",
                "mais",
                "as",
                "dos",
                "como",
                "mas",
                "ao",
                "ele",
                "das",
                "tem",
                "seu",
                "sua",
                "ou",
                "ser",
                "quando",
                "muito",
                "ha",
                "nos",
                "ja",
                "esta",
                "eu",
                "tambem",
                "so",
                "pelo",
                "pela",
                "ate",
                "isso",
                "ela",
                "entre",
                "depois",
                "sem",
                "mesmo",
                "aos",
                "seus",
                "quem",
                "nas",
                "me",
                "esse",
                "eles",
                "voce",
                "essa",
                "num",
                "nem",
                "suas",
                "meu",
                "minha",
                "numa",
                "pelos",
                "elas",
                "qual",
                "nos",
                "lhe",
                "deles",
                "essas",
                "esses",
                "pelas",
                "este",
                "dele",
                "tu",
                "te",
                "voces",
                "vos",
                "lhes",
                "meus",
                "minhas",
                "teu",
                "tua",
                "teus",
                "tuas",
                "nosso",
                "nossa",
                "nossos",
                "nossas",
                "dela",
                "delas",
                "uma",
                "uns",
                "umas",
                "lhe",
                "lhes",
                "seu",
                "sua",
                "seus",
                "suas",
                "todo",
                "toda",
                "todos",
                "todas",
                "outro",
                "outra",
                "outros",
                "outras",
                "algum",
                "alguma",
                "alguns",
                "algumas",
                "nenhum",
                "nenhuma",
                "nenhuns",
                "nenhumas",
            }
            words = re.findall("\\b\\w+\\b", doc_text.lower())
            filtered_words = [
                w
                for w in words
                if w not in stop_words and len(w) > 3 and (not w.isdigit())
            ]
            common_words = [
                word for word, count in Counter(filtered_words).most_common(8)
            ]
            async with self:
                repo = await self.get_state(RepositoryState)
                for doc in repo.documents:
                    if doc["id"] == doc_id:
                        doc["entities"] = entities
                        doc["auto_keywords"] = common_words
                        break
                self.is_extracting = False
                yield rx.toast.success("Metadata extraction (NER) completed.")
        except Exception as e:
            logging.exception(f"NER Extraction failed: {e}")
            async with self:
                self.is_extracting = False
                yield rx.toast.error("Metadata extraction failed.")