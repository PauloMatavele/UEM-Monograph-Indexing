import reflex as rx
from app.states.repository_state import RepositoryState
from app.components.document_card import document_card
import reflex as rx
from app.states.repository_state import RepositoryState
from app.components.document_card import document_card
from app.states.semantic_state import SemanticIndexingState


def repository_view() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.div(
                    rx.el.div(
                        rx.el.h2(
                            "Document Repository",
                            class_name="text-2xl font-bold text-gray-900",
                        ),
                        rx.el.p(
                            "Browse and manage indexed monographs.",
                            class_name="text-gray-500",
                        ),
                    ),
                    rx.cond(
                        SemanticIndexingState.is_loading_model,
                        rx.el.div(
                            rx.el.span(
                                "Processing Embeddings...",
                                class_name="text-sm font-medium text-blue-600",
                            ),
                            rx.el.div(
                                rx.el.div(
                                    class_name=f"h-1.5 rounded-full bg-blue-600 transition-all duration-300",
                                    style={
                                        "width": f"{SemanticIndexingState.processing_progress}%"
                                    },
                                ),
                                class_name="w-32 h-1.5 bg-blue-100 rounded-full overflow-hidden",
                            ),
                            class_name="flex flex-col items-end gap-2",
                        ),
                    ),
                    class_name="flex justify-between items-start mb-8",
                ),
                class_name="w-full",
            ),
            rx.cond(
                RepositoryState.documents.length() == 0,
                rx.el.div(
                    rx.icon("folder-open", class_name="w-16 h-16 text-gray-300 mb-4"),
                    rx.el.h3(
                        "No documents found",
                        class_name="text-lg font-medium text-gray-900",
                    ),
                    rx.el.p(
                        "Upload documents to get started.",
                        class_name="text-gray-500 mt-1",
                    ),
                    rx.el.button(
                        "Go to Upload",
                        on_click=lambda: RepositoryState.set_active_tab("upload"),
                        class_name="mt-6 px-6 py-2 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 transition-colors",
                    ),
                    class_name="flex flex-col items-center justify-center py-20 bg-white rounded-xl border border-dashed border-gray-300",
                ),
                rx.el.div(
                    rx.foreach(
                        RepositoryState.documents, lambda doc: document_card(doc)
                    ),
                    class_name="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6",
                ),
            ),
            class_name="max-w-7xl mx-auto",
        ),
        class_name="flex-1 p-8 overflow-y-auto bg-gray-50/50 min-h-screen",
    )