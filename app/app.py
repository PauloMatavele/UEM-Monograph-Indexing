import reflex as rx
from app.states.repository_state import RepositoryState
from app.components.sidebar import sidebar
from app.components.upload_view import upload_view
from app.components.repository_view import repository_view
from app.components.document_modal import document_modal
from app.components.search_view import search_view


def index() -> rx.Component:
    return rx.el.div(
        document_modal(),
        sidebar(),
        rx.el.main(
            rx.match(
                RepositoryState.active_tab,
                ("upload", upload_view()),
                ("repository", repository_view()),
                ("search", search_view()),
                upload_view(),
            ),
            class_name="flex-1 min-w-0 overflow-hidden",
        ),
        class_name="flex w-full min-h-screen font-['Inter'] bg-white",
    )


app = rx.App(
    theme=rx.theme(appearance="light"),
    head_components=[
        rx.el.link(rel="preconnect", href="https://fonts.googleapis.com"),
        rx.el.link(rel="preconnect", href="https://fonts.gstatic.com", cross_origin=""),
        rx.el.link(
            href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap",
            rel="stylesheet",
        ),
    ],
)
app.add_page(index, route="/")