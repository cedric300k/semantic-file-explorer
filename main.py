import gradio as gr

from src.database import (
    create_database,
    extract_pending_text,
    search_files,
    sync_files,
)
from src.scanner import scan_files


engine = create_database()


def scan_directory(directory_path: str) -> tuple[str, list[list[str]]]:
    files_metadata = scan_files(directory_path)
    sync_files(engine, files_metadata)
    extract_pending_text(engine)
    return f"Indexed {len(files_metadata)} files.", search_files(engine, "")


def search_content(query: str) -> list[list[str]]:
    return search_files(engine, query)


with gr.Blocks(title="Semantic File Explorer") as app:
    gr.Markdown("# Semantic File Explorer")

    directory = gr.Textbox(label="Directory", value="test_desktop")
    scan_button = gr.Button("Scan directory")
    scan_status = gr.Textbox(label="Status", interactive=False)

    query = gr.Textbox(label="Keyword", placeholder="Search extracted file content")
    search_button = gr.Button("Search")

    results = gr.Dataframe(
        headers=["File", "Media type", "Path", "Preview"],
        datatype=["str", "str", "str", "str"],
        interactive=False,
    )

    scan_button.click(scan_directory, inputs=directory, outputs=[scan_status, results])
    search_button.click(search_content, inputs=query, outputs=results)
    query.submit(search_content, inputs=query, outputs=results)


if __name__ == "__main__":
    app.launch()
