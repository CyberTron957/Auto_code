import os
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import pyautogui
import random
import time
import pyperclip
from pynput.keyboard import Controller, Key, Listener
from google import genai
from google.genai import types
import platform


os_name = platform.system()

keyboard_controller = Controller()

class CodeTypingBot:

    def __init__(self):
        self.stop_typing = False
        self.cancel_typing = threading.Event()
        self.previous_clipboard_content = ""
        self.humantype = False
        self.speed_frame = None
        self.monitor_thread = None

        self.setup_ui()
        self.setup_keyboard_listener()

    def setup_ui(self):
        self.root = tk.Tk()
        self.root.title("AutoCode")
        self.root.geometry("450x570")

        self.model_var = tk.StringVar(value=os.environ.get("GEMINI_MODEL", "gemini-3.8-flash"))
        self.lang_var = tk.StringVar(value="python")
        self.checkbox_var = tk.IntVar()
        self.typing_delay = 0.15
        self.speed_var = tk.DoubleVar(value=self.typing_delay)
        self.speed_var.trace_add("write", self.update_typing_delay)


        self.create_widgets()


    def quit_program(self):
        self.stop_typing = True
        self.cancel_typing.set()
        messagebox.showinfo("Info", "Program is closing")
        self.root.quit()
        self.root.destroy()


    def create_widgets(self):
        instructions= '''1. Click Start and copy a prompt from your editor.
        2. AutoCode moves to the next field and types the result.
        3. Press '~' to cancel typing.

        *Quit and restart the program if any error'''
        report='''Report bugs at: https://github.com/CyberTron957/Auto_code'''

        ttk.Label(self.root, text="Select Model:").pack(pady=5)
        ttk.Combobox(self.root, textvariable=self.model_var, values=["gemini-3.8-flash"]).pack(pady=5)

        ttk.Label(self.root, text="Select Language:").pack(pady=5)
        ttk.Combobox(self.root, textvariable=self.lang_var, values=["python", "java", "C","C++"]).pack(pady=5)

        self.human_type_checkbox = ttk.Checkbutton(self.root, text="Human-like Typing", variable=self.checkbox_var, command=self.toggle_human_typing)
        self.human_type_checkbox.pack(pady=10)

        # Create the slider widgets but don't pack them yet
        self.speed_frame = ttk.Frame(self.root)
        self.speed_label = ttk.Label(self.speed_frame, text="Typing Speed:")
        self.speed_slider = ttk.Scale(self.speed_frame, from_=0.01, to=0.25, orient='horizontal', variable=self.speed_var, length=200)
        self.speed_labels = ttk.Label(self.speed_frame, text="Fast                   Medium                   Slow")

        ttk.Button(self.root, text="Start", command=self.start_monitoring).pack(pady=10)
        ttk.Button(self.root, text="Stop", command=self.quit_program).pack(pady=10)
        #ttk.Button(self.root, text="Restart", command=self.restart_monitoring).pack(pady=10)
        self.title_label = tk.Label(self.root, text="Instructions:", font=("Arial", 16, "bold"))
        self.title_label.pack(pady=5)
        self.title_label = tk.Label(self.root, text=instructions, font=("Arial", 11))
        self.title_label.pack(pady=10)
        # Replace Label with Text widget for selectable text
        self.instructions_text = tk.Text(self.root, wrap='word', height=1, width=50, font=("Arial", 8))
        self.instructions_text.insert('1.0', report)
        self.instructions_text.config(state='disabled')  # Make the text widget read-only
        self.instructions_text.pack(pady=10)

    def update_typing_delay(self, *_):
        self.typing_delay = self.speed_var.get()

    def toggle_human_typing(self):
        if self.checkbox_var.get():
            self.speed_frame.pack(pady=5)
            self.speed_label.pack()
            self.speed_slider.pack()
            self.speed_labels.pack()
            self.humantype = True
        else:
            self.speed_frame.pack_forget()
            self.humantype = False

    def setup_keyboard_listener(self):
        listener = Listener(on_press=self.on_press)
        listener.start()

    def fast_type(self, text):
        for char in text:
            if self.cancel_typing.is_set():
                return
            if char == '\n':
                keyboard_controller.press(Key.enter)
                keyboard_controller.release(Key.enter)
            else:
                keyboard_controller.press(char)
                keyboard_controller.release(char)
            time.sleep(0.01)

    def type_text_human_like(self, text):
        for char in text:
            if self.cancel_typing.is_set():
                return
            keyboard_controller.tap(Key.enter if char == "\n" else char)
            time.sleep(0.01 + random.uniform(0, self.typing_delay))


    def remove_indents(self, text):
        return "\n".join(line.lstrip() for line in text.splitlines())

    def monitor_clipboard_and_type(self, api_key, model_name, language):
        instruction = f"Return only {language} code, without Markdown or comments."
        if language.casefold() == "java":
            instruction += " Use Scanner for input and omit the public class modifier."

        try:
            with genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=30000)) as client:
                self.previous_clipboard_content = pyperclip.paste()
                while not self.stop_typing:
                    prompt = pyperclip.paste()
                    if prompt != self.previous_clipboard_content:
                        self.previous_clipboard_content = prompt
                        if prompt.strip():
                            self.cancel_typing.clear()
                            if self.stop_typing:
                                return
                            response = client.models.generate_content(
                                model=model_name,
                                contents=prompt,
                                config=types.GenerateContentConfig(system_instruction=instruction),
                            )
                            if response.text and not self.cancel_typing.is_set():
                                self.type_into_editor(response.text)
                    time.sleep(0.5)
        except Exception as error:
            message = f"AutoCode stopped ({type(error).__name__}). Check your API key, model, and connection."
            if not self.stop_typing:
                self.root.after(0, messagebox.showerror, "AutoCode", message)

    def type_into_editor(self, code):
        if self.cancel_typing.is_set():
            return
        keyboard_controller.tap(Key.tab)
        if self.cancel_typing.wait(0.5):
            return
        pyautogui.hotkey("command" if os_name == "Darwin" else "ctrl", "a")
        if self.humantype:
            self.type_text_human_like(code)
        else:
            self.fast_type(code)

    def start_monitoring(self):
        if self.monitor_thread is not None and self.monitor_thread.is_alive():
            return
        api_key = os.environ.get("GEMINI_API_KEY", "").strip()
        if not api_key:
            messagebox.showerror("AutoCode", "Set GEMINI_API_KEY before launching AutoCode.")
            return
        model_name = self.model_var.get().strip()
        language = self.lang_var.get().strip()
        if not model_name or not language:
            messagebox.showerror("AutoCode", "Choose a model and language.")
            return

        self.stop_typing = False
        self.monitor_thread = threading.Thread(
            target=self.monitor_clipboard_and_type,
            args=(api_key, model_name, language),
            daemon=True,
        )
        self.monitor_thread.start()

    def stop_typing_text(self):
        self.cancel_typing.set()



    def on_press(self, key):
        try:
            if key.char == '~':
                self.stop_typing_text()
        except AttributeError:
            pass

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    bot = CodeTypingBot()
    bot.run()
