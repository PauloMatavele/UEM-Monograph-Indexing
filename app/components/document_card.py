import reflex as rx
from app.states.repository_state import RepositoryState, Document


def status_badge(status: str) -> rx.Component:
    return rx.match(
        status,
        (
            "Processing",
            rx.el.span(
                "Processing",
                class_name="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800",
            ),
        ),
        (
            "Ready",
            rx.el.span(
                "Indexed",
                class_name="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800",
            ),
        ),
        (
            "Error",
            rx.el.span(
                "Error",
                class_name="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-800",
            ),
        ),
        rx.el.span(
            status,
            class_name="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-gray-100 text-gray-800",
        ),
    )


def embedding_badge(status: str) -> rx.Component:
    return rx.match(
        status,
        (
            "completed",
            rx.el.div(
                rx.icon("database", class_name="w-3 h-3 mr-1"),
                "Vectorized",
                class_name="inline-flex items-center px-2 py-0.5 rounded text-[10px] font-medium bg-blue-50 text-blue-700 border border-blue-100",
            ),
        ),
        (
            "processing",
            rx.el.div(
                rx.spinner(size="1", class_name="mr-1"),
                "Indexing...",
                class_name="inline-flex items-center px-2 py-0.5 rounded text-[10px] font-medium bg-purple-50 text-purple-700 border border-purple-100",
            ),
        ),
        (
            "failed",
            rx.el.div(
                rx.icon("badge_alert", class_name="w-3 h-3 mr-1"),
                "Index Failed",
                class_name="inline-flex items-center px-2 py-0.5 rounded text-[10px] font-medium bg-red-50 text-red-700 border border-red-100",
            ),
        ),
        (
            "pending",
            rx.el.div(
                rx.icon("clock", class_name="w-3 h-3 mr-1"),
                "Queued",
                class_name="inline-flex items-center px-2 py-0.5 rounded text-[10px] font-medium bg-gray-50 text-gray-600 border border-gray-200",
            ),
        ),
        rx.el.div(),
    )


def document_card(doc: Document) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.icon("file-text", class_name="w-8 h-8 text-blue-600 mb-3"),
                status_badge(doc["status"]),
                class_name="flex justify-between items-start w-full",
            ),
            rx.el.h3(
                doc["title"],
                class_name="text-lg font-bold text-gray-900 mb-1 line-clamp-2 min-h-[3.5rem]",
            ),
            rx.el.p(doc["author"], class_name="text-sm text-gray-600 font-medium mb-4"),
            rx.el.div(
                rx.el.div(
                    rx.el.span(
                        doc["year"],
                        class_name="text-xs text-gray-500 bg-gray-100 px-2 py-1 rounded",
                    ),
                    rx.el.span(doc["file_size"], class_name="text-xs text-gray-500"),
                    embedding_badge(doc["embedding_status"]),
                    class_name="flex items-center gap-3 flex-wrap",
                ),
                class_name="flex items-center justify-between mt-auto pt-4 border-t border-gray-100 w-full",
            ),
            class_name="flex flex-col h-full",
        ),
        rx.el.div(
            rx.el.button(
                "View Details",
                on_click=lambda: RepositoryState.toggle_modal(doc),
                class_name="text-sm font-medium text-blue-600 hover:text-blue-700 p-2 hover:bg-blue-50 rounded-md transition-colors",
            ),
            rx.el.button(
                rx.icon("trash-2", class_name="w-4 h-4"),
                on_click=lambda: RepositoryState.delete_document(doc["id"]),
                class_name="text-gray-400 hover:text-red-600 p-2 hover:bg-red-50 rounded-md transition-colors",
            ),
            class_name="flex items-center justify-between mt-4 pt-2",
        ),
        class_name="bg-white p-6 rounded-xl border border-gray-200 shadow-sm hover:shadow-md transition-shadow flex flex-col justify-between h-full",
    )