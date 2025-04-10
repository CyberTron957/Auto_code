# AutoCode

A Tkinter desktop experiment that turned clipboard prompts into code typed
directly into an editor. Built in 2024–2025 with Python and Google Gemini.

## How it worked

1. Choose a programming language and a Gemini model in the desktop window.
2. Start clipboard monitoring and copy a coding prompt.
3. AutoCode sends the prompt to Gemini and types the generated code into the
   next field using simulated keystrokes.

The interface offers fast typing and an adjustable delay. **Stop** ends
clipboard monitoring, and **~** cancels the current typing operation.

## Run the desktop client

From the repository directory, in Windows PowerShell:

```powershell
py -m pip install -r requirements.txt
$env:GEMINI_API_KEY = "your-api-key"
py src/autocode.py
```

Enter a Gemini model available to your API key. The preset model names are
from the original prototype. Use a scratch editor or form for your first run
so that the next field can be safely replaced.

## Repository layout

| Path | Contents |
| --- | --- |
| [`src/`](src/) | Runnable Tkinter client. Start with [`autocode.py`](src/autocode.py). |
| [`archive/`](archive/) | February 2025 source snapshot, including the original desktop clients and Flask upload server. |
| [`requirements.txt`](requirements.txt) | Python dependencies for the desktop client. |

See the [archive notes](archive/README.md) for the original entry points and
snapshot details.
