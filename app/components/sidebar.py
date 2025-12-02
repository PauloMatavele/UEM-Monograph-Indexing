import reflex as rx
from app.states.repository_state import RepositoryState
from app.states.semantic_state import SemanticIndexingState


def sidebar_item(icon: str, label: str, value: str) -> rx.Component:
    return rx.el.button(
        rx.icon(icon, class_name="w-5 h-5"),
        rx.el.span(label, class_name="font-medium"),
        class_name=rx.cond(
            RepositoryState.active_tab == value,
            "flex items-center w-full gap-3 px-4 py-3 text-blue-600 bg-blue-50 rounded-lg transition-colors",
            "flex items-center w-full gap-3 px-4 py-3 text-gray-600 hover:bg-gray-50 hover:text-gray-900 rounded-lg transition-colors",
        ),
        on_click=lambda: RepositoryState.set_active_tab(value),
    )


def sidebar() -> rx.Component:
    return rx.el.aside(
        rx.el.div(
            rx.el.div(
                rx.icon("library", class_name="w-8 h-8 text-blue-600"),
                rx.el.div(
                    rx.el.h1(
                        "UEM Indexer", class_name="text-xl font-bold text-gray-900"
                    ),
                    rx.el.p("Academic Monographs", class_name="text-xs text-gray-500"),
                ),
                class_name="flex items-center gap-3 px-2 mb-8",
            ),
            rx.el.nav(
                sidebar_item("upload", "Upload Document", "upload"),
                sidebar_item("database", "Repository", "repository"),
                sidebar_item("search", "Semantic Search", "search"),
                class_name="space-y-2",
            ),
            rx.el.div(
                rx.el.div(
                    rx.el.p(
                        "Total Indexed",
                        class_name="text-xs font-semibold text-gray-500 uppercase mb-2",
                    ),
                    rx.el.div(
                        rx.icon("file-text", class_name="w-4 h-4 text-gray-400"),
                        rx.el.span(
                            RepositoryState.documents.length().to_string(),
                            class_name="text-2xl font-bold text-gray-900",
                        ),
                        class_name="flex items-center gap-2",
                    ),
                    class_name="bg-gray-50 rounded-xl p-4 border border-gray-100",
                ),
                rx.el.div(
                    rx.el.p(
                        "Index Stats",
                        class_name="text-xs font-semibold text-gray-500 uppercase mb-2",
                    ),
                    rx.el.div(
                        rx.el.div(
                            rx.el.span("Vectors:", class_name="text-xs text-gray-400"),
                            rx.el.span(
                                SemanticIndexingState.total_vectors.to_string(),
                                class_name="text-sm font-mono font-medium text-gray-700",
                            ),
                            class_name="flex justify-between items-center",
                        ),
                        rx.el.div(
                            rx.el.span("Size:", class_name="text-xs text-gray-400"),
                            rx.el.span(
                                f"{SemanticIndexingState.index_size_mb} MB",
                                class_name="text-sm font-mono font-medium text-gray-700",
                            ),
                            class_name="flex justify-between items-center mt-1",
                        ),
                        class_name="flex flex-col",
                    ),
                    class_name="bg-gray-50 rounded-xl p-4 border border-gray-100 mt-4",
                ),
                class_name="mt-auto pt-8",
            ),
            class_name="flex flex-col h-full px-6 py-6",
        ),
        class_name="w-72 h-screen bg-white border-r border-gray-200 hidden md:block sticky top-0",
    )