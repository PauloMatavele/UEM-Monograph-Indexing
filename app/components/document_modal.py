import reflex as rx
from app.states.repository_state import RepositoryState
from app.states.recommendation_state import RecommendationState


def document_modal() -> rx.Component:
    doc = RepositoryState.selected_document
    return rx.radix.primitives.dialog.root(
        rx.radix.primitives.dialog.portal(
            rx.radix.primitives.dialog.overlay(
                class_name="fixed inset-0 bg-black/50 backdrop-blur-sm z-50"
            ),
            rx.radix.primitives.dialog.content(
                rx.radix.primitives.dialog.title(
                    "Document Details", class_name="sr-only"
                ),
                rx.cond(
                    doc,
                    rx.el.div(
                        rx.el.div(
                            rx.el.div(
                                rx.el.h3(
                                    "Document Details",
                                    class_name="text-lg font-semibold text-gray-900",
                                ),
                                rx.radix.primitives.dialog.close(
                                    rx.el.button(
                                        rx.icon(
                                            "x", class_name="w-5 h-5 text-gray-500"
                                        ),
                                        class_name="p-1 hover:bg-gray-100 rounded-full",
                                    )
                                ),
                                class_name="flex items-center justify-between mb-6 border-b border-gray-100 pb-4",
                            ),
                            rx.el.div(
                                rx.el.div(
                                    rx.el.h2(
                                        doc["title"],
                                        class_name="text-2xl font-bold text-gray-900 mb-2",
                                    ),
                                    rx.el.p(
                                        rx.el.span("By ", class_name="text-gray-500"),
                                        rx.el.span(
                                            doc["author"],
                                            class_name="font-medium text-gray-900",
                                        ),
                                        rx.el.span(
                                            " • ", class_name="text-gray-400 mx-2"
                                        ),
                                        rx.el.span(
                                            doc["year"], class_name="text-gray-600"
                                        ),
                                        class_name="text-sm mb-6",
                                    ),
                                ),
                                rx.el.div(
                                    rx.el.h4(
                                        "Abstract",
                                        class_name="text-sm font-semibold text-gray-900 uppercase tracking-wide mb-2",
                                    ),
                                    rx.el.p(
                                        doc["abstract"],
                                        class_name="text-gray-600 text-sm leading-relaxed mb-6",
                                    ),
                                    class_name="bg-gray-50 p-4 rounded-lg mb-6",
                                ),
                                rx.el.div(
                                    rx.el.h4(
                                        "Keywords",
                                        class_name="text-sm font-semibold text-gray-900 uppercase tracking-wide mb-2",
                                    ),
                                    rx.el.div(
                                        rx.foreach(
                                            doc["keywords"].split(","),
                                            lambda tag: rx.el.span(
                                                tag,
                                                class_name="px-3 py-1 bg-blue-50 text-blue-700 text-xs font-medium rounded-full",
                                            ),
                                        ),
                                        class_name="flex flex-wrap gap-2 mb-6",
                                    ),
                                ),
                                rx.el.div(
                                    rx.el.h4(
                                        "Extracted Text Preview",
                                        class_name="text-sm font-semibold text-gray-900 uppercase tracking-wide mb-2",
                                    ),
                                    rx.el.div(
                                        doc["extracted_text"],
                                        class_name="w-full h-48 p-4 bg-gray-50 border border-gray-200 rounded-lg text-xs font-mono text-gray-600 overflow-y-auto whitespace-pre-wrap",
                                    ),
                                ),
                                rx.el.div(
                                    rx.el.h4(
                                        "Extracted Entities (NER)",
                                        class_name="text-sm font-semibold text-gray-900 uppercase tracking-wide mb-2 mt-6",
                                    ),
                                    rx.el.div(
                                        rx.el.div(
                                            rx.el.span(
                                                "Locations",
                                                class_name="text-xs font-semibold text-gray-500 mb-1 block",
                                            ),
                                            rx.el.div(
                                                rx.cond(
                                                    doc["entities"]["LOC"],
                                                    rx.foreach(
                                                        doc["entities"]["LOC"],
                                                        lambda item: rx.el.span(
                                                            item,
                                                            class_name="px-2 py-1 bg-blue-50 text-blue-600 text-xs rounded mr-2 mb-2 inline-block border border-blue-100",
                                                        ),
                                                    ),
                                                    rx.el.span(
                                                        "None found",
                                                        class_name="text-xs text-gray-400 italic",
                                                    ),
                                                )
                                            ),
                                        ),
                                        rx.el.div(
                                            rx.el.span(
                                                "Organizations",
                                                class_name="text-xs font-semibold text-gray-500 mb-1 block",
                                            ),
                                            rx.el.div(
                                                rx.cond(
                                                    doc["entities"]["ORG"],
                                                    rx.foreach(
                                                        doc["entities"]["ORG"],
                                                        lambda item: rx.el.span(
                                                            item,
                                                            class_name="px-2 py-1 bg-purple-50 text-purple-600 text-xs rounded mr-2 mb-2 inline-block border border-purple-100",
                                                        ),
                                                    ),
                                                    rx.el.span(
                                                        "None found",
                                                        class_name="text-xs text-gray-400 italic",
                                                    ),
                                                )
                                            ),
                                        ),
                                        rx.el.div(
                                            rx.el.span(
                                                "People",
                                                class_name="text-xs font-semibold text-gray-500 mb-1 block",
                                            ),
                                            rx.el.div(
                                                rx.cond(
                                                    doc["entities"]["PER"],
                                                    rx.foreach(
                                                        doc["entities"]["PER"],
                                                        lambda item: rx.el.span(
                                                            item,
                                                            class_name="px-2 py-1 bg-green-50 text-green-600 text-xs rounded mr-2 mb-2 inline-block border border-green-100",
                                                        ),
                                                    ),
                                                    rx.el.span(
                                                        "None found",
                                                        class_name="text-xs text-gray-400 italic",
                                                    ),
                                                )
                                            ),
                                        ),
                                        class_name="grid grid-cols-3 gap-4 bg-gray-50 p-4 rounded-lg",
                                    ),
                                    rx.el.h4(
                                        "Automatic Keywords",
                                        class_name="text-sm font-semibold text-gray-900 uppercase tracking-wide mb-2 mt-4",
                                    ),
                                    rx.el.div(
                                        rx.foreach(
                                            doc["auto_keywords"],
                                            lambda kw: rx.el.span(
                                                kw,
                                                class_name="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded mr-2 mb-2 inline-block",
                                            ),
                                        )
                                    ),
                                ),
                                rx.el.div(
                                    rx.el.div(
                                        rx.el.h4(
                                            "Similar Documents",
                                            class_name="text-sm font-semibold text-gray-900 uppercase tracking-wide",
                                        ),
                                        rx.el.button(
                                            rx.cond(
                                                RecommendationState.is_loading,
                                                rx.spinner(size="1"),
                                                "Refresh Recommendations",
                                            ),
                                            on_click=RecommendationState.get_recommendations(
                                                doc["id"]
                                            ),
                                            class_name="text-xs text-blue-600 hover:text-blue-800",
                                        ),
                                        class_name="flex justify-between items-center mb-4 mt-6",
                                    ),
                                    rx.cond(
                                        RecommendationState.recommendations.length()
                                        > 0,
                                        rx.el.div(
                                            rx.foreach(
                                                RecommendationState.recommendations,
                                                lambda rec: rx.el.div(
                                                    rx.el.div(
                                                        rx.el.h5(
                                                            rec["title"],
                                                            class_name="font-bold text-sm text-gray-900 truncate",
                                                        ),
                                                        rx.el.p(
                                                            f"{rec['author']} • {rec['year']}",
                                                            class_name="text-xs text-gray-500",
                                                        ),
                                                        class_name="flex-1 min-w-0",
                                                    ),
                                                    rx.el.div(
                                                        rx.el.span(
                                                            f"{rec['score']}%",
                                                            class_name="text-xs font-bold text-green-600 bg-green-50 px-2 py-1 rounded",
                                                        )
                                                    ),
                                                    class_name="flex items-center justify-between p-3 bg-gray-50 rounded-lg border border-gray-100",
                                                ),
                                            ),
                                            class_name="space-y-2",
                                        ),
                                        rx.el.p(
                                            "Click refresh to find similar works.",
                                            class_name="text-sm text-gray-500 italic",
                                        ),
                                    ),
                                ),
                            ),
                            class_name="p-6",
                        ),
                        class_name="bg-white rounded-2xl shadow-xl w-[800px] max-w-[95vw] max-h-[90vh] overflow-y-auto",
                    ),
                    rx.el.div("No document selected"),
                ),
                class_name="fixed top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 z-50 focus:outline-none",
            ),
        ),
        open=RepositoryState.is_modal_open,
        on_open_change=lambda open: RepositoryState.toggle_modal(None),
    )