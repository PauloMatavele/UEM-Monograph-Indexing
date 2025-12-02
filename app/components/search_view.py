import reflex as rx
from app.states.search_state import SearchState
from app.states.repository_state import RepositoryState


def search_result_card(result) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.span(
                    f"{result.score}% Match",
                    class_name=rx.cond(
                        result.score > 80,
                        "px-2 py-1 rounded bg-green-100 text-green-700 text-xs font-bold",
                        rx.cond(
                            result.score > 50,
                            "px-2 py-1 rounded bg-yellow-100 text-yellow-700 text-xs font-bold",
                            "px-2 py-1 rounded bg-gray-100 text-gray-700 text-xs font-bold",
                        ),
                    ),
                ),
                class_name="flex justify-end mb-2",
            ),
            rx.el.h3(
                result.title,
                class_name="text-lg font-bold text-blue-600 hover:underline cursor-pointer",
                on_click=lambda: RepositoryState.toggle_modal(result),
            ),
            rx.el.p(
                f"{result.author} ({result.year})",
                class_name="text-sm text-gray-600 mb-3",
            ),
            rx.el.p(
                result.abstract, class_name="text-sm text-gray-500 mb-4 line-clamp-3"
            ),
            rx.el.div(
                rx.foreach(
                    result.entities["LOC"],
                    lambda loc: rx.el.span(
                        loc,
                        class_name="px-2 py-0.5 bg-blue-50 text-blue-600 text-[10px] rounded border border-blue-100",
                    ),
                ),
                rx.foreach(
                    result.entities["ORG"],
                    lambda org: rx.el.span(
                        org,
                        class_name="px-2 py-0.5 bg-purple-50 text-purple-600 text-[10px] rounded border border-purple-100",
                    ),
                ),
                rx.foreach(
                    result.entities["PER"],
                    lambda per: rx.el.span(
                        per,
                        class_name="px-2 py-0.5 bg-green-50 text-green-600 text-[10px] rounded border border-green-100",
                    ),
                ),
                class_name="flex flex-wrap gap-2",
            ),
            class_name="p-4",
        ),
        class_name="bg-white rounded-lg border border-gray-200 shadow-sm hover:shadow-md transition-shadow",
    )


def search_view() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h2(
                "Semantic Search", class_name="text-2xl font-bold text-gray-900 mb-6"
            ),
            rx.el.div(
                rx.el.div(
                    rx.el.input(
                        placeholder="Pesquise conceitos, ex: 'impacto climático na agricultura'...",
                        on_change=SearchState.set_query,
                        class_name="w-full px-4 py-3 rounded-l-lg border border-gray-300 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none",
                        default_value=SearchState.query,
                    ),
                    rx.el.button(
                        rx.cond(
                            SearchState.is_searching,
                            rx.spinner(size="2", class_name="text-white"),
                            rx.icon("search", class_name="w-5 h-5"),
                        ),
                        on_click=SearchState.semantic_search,
                        disabled=SearchState.is_searching,
                        class_name="px-6 py-3 bg-blue-600 text-white font-medium rounded-r-lg hover:bg-blue-700 transition-colors flex items-center justify-center min-w-[80px]",
                    ),
                    class_name="flex w-full shadow-sm",
                ),
                class_name="max-w-3xl mx-auto mb-10",
            ),
            rx.el.div(
                rx.cond(
                    SearchState.results.length() > 0,
                    rx.el.div(
                        rx.el.h3(
                            f"Found {SearchState.results.length()} relevant results",
                            class_name="text-sm font-medium text-gray-500 mb-4",
                        ),
                        rx.el.div(
                            rx.foreach(SearchState.results, search_result_card),
                            class_name="grid grid-cols-1 gap-4",
                        ),
                        class_name="max-w-3xl mx-auto",
                    ),
                    rx.cond(
                        SearchState.is_searching,
                        rx.el.div(
                            rx.spinner(size="3"),
                            rx.el.p(
                                "Searching vector space...",
                                class_name="text-gray-500 mt-2",
                            ),
                            class_name="flex flex-col items-center justify-center py-20",
                        ),
                        rx.el.div(
                            rx.icon(
                                "search", class_name="w-16 h-16 text-gray-200 mb-4"
                            ),
                            rx.el.p(
                                "Enter a query to find semantically related documents.",
                                class_name="text-gray-400",
                            ),
                            class_name="flex flex-col items-center justify-center py-20",
                        ),
                    ),
                ),
                class_name="w-full",
            ),
            class_name="container mx-auto",
        ),
        class_name="flex-1 p-8 overflow-y-auto bg-gray-50/50 min-h-screen",
    )