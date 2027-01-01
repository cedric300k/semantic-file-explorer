# Semantic File Explorer

An AI-powered file explorer that lets you search personal files using natural language. It supports semantic search across audio recordings, images, and documents.

## Features

- Search files using natural-language queries.
- Find content across different file types.
- Extract text from documents and images.
- Transcribe audio recordings.
- View relevant search results and file previews.

## Requirements

- Python 3.13 or higher
- [uv](https://docs.astral.sh/uv/)
- Tesseract OCR
- Git

## Installation

Clone the repository:

```bash
git clone https://github.com/cedric300k/semantic-file-explorer.git
cd semantic-file-explorer
```

Install dependencies:

```bash
uv sync
```

Install Tesseract OCR separately and make sure it is available in your system PATH.

## Usage

1. Place your files inside the `test_desktop/` directory.
2. Run the application:

```bash
uv run python main.py
```

3. Open the Gradio interface in your browser.
4. Enter a query to find relevant files.