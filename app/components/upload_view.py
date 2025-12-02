import reflex as rx
from app.states.repository_state import RepositoryState


def form_input(
    label: str,
    placeholder: str,
    value: rx.Var,
    on_change: rx.EventHandler,
    type: str = "text",
    required: bool = False,
):
    input_element = None
    if type == "textarea":
        input_element = rx.el.textarea(
            placeholder=placeholder,
            default_value=value,
            on_change=on_change,
            class_name="w-full px-4 py-3 rounded-lg border border-gray-300 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all h-32 resize-none",
        )
    else:
        input_element = rx.el.input(
            type=type,
            placeholder=placeholder,
            on_change=on_change,
            class_name="w-full px-4 py-3 rounded-lg border border-gray-300 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all",
            default_value=value,
        )
    return rx.el.div(
        rx.el.label(
            label,
            rx.cond(required, rx.el.span(" *", class_name="text-red-500"), ""),
            class_name="block text-sm font-semibold text-gray-700 mb-2",
        ),
        input_element,
        class_name="w-full",
    )


def upload_view() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h2(
                "Upload Monograph", class_name="text-2xl font-bold text-gray-900 mb-2"
            ),
            rx.el.p(
                "Add new academic documents to the semantic index.",
                class_name="text-gray-500 mb-8",
            ),
            rx.el.div(
                rx.el.div(
                    rx.el.label(
                        "Document File",
                        class_name="block text-sm font-semibold text-gray-700 mb-2",
                    ),
                    rx.upload.root(
                        rx.el.div(
                            rx.icon(
                                "cloud-upload",
                                class_name="w-12 h-12 text-blue-500 mb-4",
                            ),
                            rx.el.p(
                                rx.el.span(
                                    "Click to upload",
                                    class_name="font-semibold text-blue-600",
                                ),
                                " or drag and drop",
                                class_name="text-lg text-gray-700 mb-1",
                            ),
                            rx.el.p(
                                "PDF files only (max. 50MB)",
                                class_name="text-sm text-gray-500",
                            ),
                            class_name="flex flex-col items-center justify-center w-full h-64 border-2 border-blue-100 border-dashed rounded-xl bg-blue-50/50 hover:bg-blue-50 transition-colors cursor-pointer",
                        ),
                        id="upload_pdf",
                        accept={"application/pdf": [".pdf"]},
                        max_files=1,
                        max_size=50 * 1024 * 1024,
                        class_name="w-full",
                    ),
                    rx.el.div(
                        rx.foreach(
                            rx.selected_files("upload_pdf"),
                            lambda file: rx.el.div(
                                rx.icon(
                                    "file-text", class_name="w-5 h-5 text-blue-600"
                                ),
                                rx.el.span(
                                    file,
                                    class_name="text-sm font-medium text-gray-700 truncate flex-1",
                                ),
                                rx.el.button(
                                    rx.icon("x", class_name="w-4 h-4"),
                                    on_click=rx.clear_selected_files("upload_pdf"),
                                    class_name="text-gray-400 hover:text-red-500",
                                ),
                                class_name="flex items-center gap-3 p-3 mt-4 bg-white border border-gray-200 rounded-lg shadow-sm",
                            ),
                        ),
                        class_name="w-full",
                    ),
                    class_name="col-span-1",
                ),
                rx.el.div(
                    rx.el.div(
                        form_input(
                            "Title",
                            "Enter monograph title",
                            RepositoryState.upload_title,
                            RepositoryState.set_upload_title,
                            required=True,
                        ),
                        form_input(
                            "Author",
                            "Enter primary author",
                            RepositoryState.upload_author,
                            RepositoryState.set_upload_author,
                            required=True,
                        ),
                        class_name="grid grid-cols-1 gap-6 mb-6",
                    ),
                    rx.el.div(
                        form_input(
                            "Publication Year",
                            "YYYY",
                            RepositoryState.upload_year,
                            RepositoryState.set_upload_year,
                            type="number",
                        ),
                        form_input(
                            "Keywords",
                            "Comma separated keywords",
                            RepositoryState.upload_keywords,
                            RepositoryState.set_upload_keywords,
                        ),
                        class_name="grid grid-cols-2 gap-6 mb-6",
                    ),
                    form_input(
                        "Abstract (Portuguese)",
                        "Paste the abstract text here...",
                        RepositoryState.upload_abstract,
                        RepositoryState.set_upload_abstract,
                        type="textarea",
                    ),
                    rx.el.div(
                        rx.el.button(
                            rx.cond(
                                RepositoryState.is_uploading,
                                rx.el.div(
                                    rx.spinner(size="2"),
                                    " Processing...",
                                    class_name="flex items-center gap-2",
                                ),
                                "Upload & Index Document",
                            ),
                            on_click=RepositoryState.handle_upload(
                                rx.upload_files(upload_id="upload_pdf")
                            ),
                            disabled=RepositoryState.is_uploading,
                            class_name="w-full py-3 px-6 bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white font-semibold rounded-lg shadow-sm transition-all mt-8 flex items-center justify-center",
                        ),
                        class_name="w-full",
                    ),
                    class_name="col-span-1 bg-white p-6 rounded-xl border border-gray-200 shadow-sm",
                ),
                class_name="grid grid-cols-1 lg:grid-cols-2 gap-8",
            ),
            class_name="max-w-5xl mx-auto",
        ),
        class_name="flex-1 p-8 overflow-y-auto bg-gray-50/50 min-h-screen",
    )