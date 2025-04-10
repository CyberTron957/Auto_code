# AutoCode

A Tkinter desktop experiment that turned clipboard prompts into code typed
directly into an editor. Built in 2024–2025 with Python and Google Gemini.

## How it worked

1. Choose a programming language and a Gemini model in the desktop window.
2. Start clipboard monitoring and copy a coding prompt.
3. AutoCode sends the prompt to Gemini and types the generated code into the
   next field using simulated keystrokes.

The interface offered fast typing and an adjustable-speed mode.

## Source

| File | What it contains |
| --- | --- |
| [Windows client](windows.py) | The original desktop script published in this repository |
| [Archived Tkinter client](archive/tkinter/new_gemini.py) | The desktop experiment with session analytics |
| [Archived Windows variant](archive/tkinter/windows.py) | The Windows script from the February 2025 snapshot |
| [Archived Flask server](archive/tkinter/server.py) | The upload endpoint for analytics and logs |

This repository preserves the prototype as a historical project. The
[archive notes](archive/README.md) describe the snapshot and its configuration
placeholders. The clients use legacy Gemini model names and may reference
services that have since retired.
