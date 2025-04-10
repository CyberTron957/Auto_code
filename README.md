# AutoCode

A Tkinter desktop experiment that turned clipboard prompts into code typed
directly into an editor. Built in 2024–2025 with Python and Google Gemini.

## How it worked

1. Choose a programming language and a Gemini model in the desktop window.
2. Start clipboard monitoring and copy a coding prompt.
3. AutoCode sends the prompt to Gemini and types the generated code into the
   next field using simulated keystrokes.

The interface offers fast typing and an adjustable delay. **Stop** closes
AutoCode, and **~** cancels the current typing operation.

## Run the desktop client

From the repository directory, in Windows PowerShell:

```powershell
py -m pip install -r requirements.txt
$env:GEMINI_API_KEY = "your-api-key"
py autocode.py
```

Click **Start**, switch to your editor or form, and copy a prompt. AutoCode
tabs to the next field and replaces its contents with the generated code.
Start with a scratch document. You can enter a different Gemini model in
the app if your API key has access to a different model.

## Repository layout

| Path | Contents |
| --- | --- |
| [`autocode.py`](autocode.py) | Tkinter desktop client and application entry point. |
| [`desktop_analytics.py`](desktop_analytics.py) | Original desktop variant with session analytics. |
| [`analytics_server.py`](analytics_server.py) | Original Flask server for analytics and log uploads. |
| [`requirements.txt`](requirements.txt) | Python dependencies for running `autocode.py`. |

Run `autocode.py` for the local clipboard workflow. The analytics files
document the original telemetry implementation. The desktop app runs without
the Flask server.
