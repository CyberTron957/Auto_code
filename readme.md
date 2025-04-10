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
py windows.py
```

Enter a Gemini model available to your API key. The preset model names are
from the original prototype. Use a scratch editor or form for your first run
so that the next field can be safely replaced.

## Source

| File | What it contains |
| --- | --- |
| [Windows client](windows.py) | The desktop entry point and clipboard-to-editor workflow |
| [Archived Tkinter client](archive/tkinter/new_gemini.py) | The desktop experiment with session analytics |
| [Archived Windows variant](archive/tkinter/windows.py) | The Windows script from the February 2025 snapshot |
| [Archived Flask server](archive/tkinter/server.py) | The upload endpoint for analytics and logs |

This repository preserves the prototype as a historical project. The
[archive notes](archive/README.md) describe the snapshot and its configuration
placeholders. The archived clients may reference services that have since
retired.
