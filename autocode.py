import os
import platform
import random
import threading
import tkinter as tk
from queue import Empty, SimpleQueue
from tkinter import messagebox, ttk

import google.generativeai as genai
import pyautogui
import pyperclip
from pynput.keyboard import Controller, Key, Listener


class CodeTypingBot:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("AutoCode")
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

        self.model = tk.StringVar(value="gemini-1.5-flash")
        self.language = tk.StringVar(value="python")
        self.adjustable_speed = tk.BooleanVar()
        self.speed = tk.DoubleVar(value=0.15)
        self.status = tk.StringVar(value="Ready")

        self.keyboard = Controller()
        self.modifier = "command" if platform.system() == "Darwin" else "ctrl"
        self.stop_requested = threading.Event()
        self.cancel_typing = threading.Event()
        self.messages = SimpleQueue()
        self.worker = None

        self.build_ui()
        self.listener = Listener(on_press=self.on_key_press)
        self.listener.start()
        self.root.after(100, self.update_status)

    def build_ui(self):
        frame = ttk.Frame(self.root, padding=24)
        frame.grid(sticky="nsew")
        frame.columnconfigure(1, weight=1)

        ttk.Label(frame, text="AutoCode", font=("TkDefaultFont", 18, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w"
        )
        ttk.Label(
            frame,
            text="Start monitoring, then copy a prompt in your editor.\n"
            "AutoCode types into the next field. Press ~ to cancel typing.",
            justify="left",
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(6, 20))

        ttk.Label(frame, text="Model").grid(row=2, column=0, sticky="w", padx=(0, 12))
        ttk.Combobox(
            frame, textvariable=self.model,
            values=("gemini-1.5-flash", "gemini-1.5-pro"),
        ).grid(row=2, column=1, sticky="ew")
        ttk.Label(frame, text="Language").grid(row=3, column=0, sticky="w")
        ttk.Combobox(
            frame, textvariable=self.language, values=("python", "java", "C", "C++"),
        ).grid(row=3, column=1, sticky="ew", pady=8)

        ttk.Checkbutton(
            frame, text="Adjustable typing delay", variable=self.adjustable_speed,
            command=self.update_speed_control,
        ).grid(row=4, column=0, columnspan=2, sticky="w", pady=(4, 0))
        ttk.Label(frame, text="Delay").grid(row=5, column=0, sticky="w")
        self.speed_slider = ttk.Scale(frame, from_=0.01, to=0.25, variable=self.speed)
        self.speed_slider.grid(row=5, column=1, sticky="ew")
        self.update_speed_control()

        controls = ttk.Frame(frame)
        controls.grid(row=6, column=0, columnspan=2, sticky="w", pady=(18, 8))
        self.start_button = ttk.Button(controls, text="Start", command=self.start_monitoring)
        self.start_button.pack(side="left")
        self.stop_button = ttk.Button(controls, text="Stop", command=self.stop_monitoring)
        self.stop_button.pack(side="left", padx=(8, 0))
        self.stop_button.state(["disabled"])
        ttk.Label(frame, textvariable=self.status, wraplength=350).grid(
            row=7, column=0, columnspan=2, sticky="w"
        )

    def update_speed_control(self):
        self.speed_slider.state(["!disabled"] if self.adjustable_speed.get() else ["disabled"])

    def start_monitoring(self):
        if self.worker is not None and self.worker.is_alive():
            return
        api_key = os.environ.get("GEMINI_API_KEY", "").strip()
        if not api_key:
            messagebox.showerror("Gemini API key", "Set GEMINI_API_KEY before starting AutoCode.")
            return
        model_name = self.model.get().strip()
        language = self.language.get().strip()
        if not model_name or not language:
            messagebox.showerror("AutoCode", "Choose a model and language first.")
            return

        delay = self.speed.get() if self.adjustable_speed.get() else 0
        self.stop_requested.clear()
        self.cancel_typing.clear()
        self.start_button.state(["disabled"])
        self.stop_button.state(["!disabled"])
        self.status.set("Starting clipboard monitor…")
        self.worker = threading.Thread(
            target=self.monitor_clipboard, args=(api_key, model_name, language, delay),
            daemon=True,
        )
        self.worker.start()

    def monitor_clipboard(self, api_key, model_name, language, delay):
        try:
            instruction = f"Output only {language} code, without Markdown, comments, or indentation."
            if language.casefold() == "java":
                instruction += " Use Scanner for input and omit the public class modifier."
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel(model_name=model_name, system_instruction=instruction)
            previous_text = pyperclip.paste()
            self.messages.put("Monitoring clipboard")

            while not self.stop_requested.wait(0.5):
                text = pyperclip.paste()
                if not text.strip() or text == previous_text:
                    previous_text = text
                    continue
                previous_text = text
                self.cancel_typing.clear()
                if self.stop_requested.is_set():
                    return

                self.messages.put("Generating code…")
                response = model.generate_content(text, request_options={"timeout": 30})
                if not self.cancel_typing.is_set():
                    code = "\n".join(line.lstrip() for line in response.text.splitlines())
                    if code.strip():
                        self.messages.put("Typing code…")
                        self.type_into_editor(code, delay)
                self.messages.put("Monitoring clipboard")
        except Exception as error:
            self.messages.put(f"Stopped after an error ({type(error).__name__}). Check the model, API key, and connection.")

    def type_into_editor(self, code, delay):
        if self.cancel_typing.is_set():
            return
        self.keyboard.tap(Key.tab)
        if self.cancel_typing.wait(0.5):
            return
        pyautogui.hotkey(self.modifier, "a")
        if self.cancel_typing.wait(2):
            return

        for char in code:
            if self.cancel_typing.is_set():
                return
            self.keyboard.tap(Key.enter if char == "\n" else char)
            if self.cancel_typing.wait(0.01 + random.uniform(0, delay)):
                return

    def on_key_press(self, key):
        if getattr(key, "char", None) == "~":
            self.cancel_typing.set()

    def stop_monitoring(self):
        self.stop_requested.set()
        self.cancel_typing.set()
        self.stop_button.state(["disabled"])
        self.status.set("Stopping…")

    def update_status(self):
        try:
            while True:
                message = self.messages.get_nowait()
                if not self.stop_requested.is_set():
                    self.status.set(message)
        except Empty:
            pass

        if self.worker is not None and not self.worker.is_alive():
            self.worker = None
            self.start_button.state(["!disabled"])
            self.stop_button.state(["disabled"])
            if self.stop_requested.is_set():
                self.status.set("Ready")
        self.root.after(100, self.update_status)

    def close(self):
        self.stop_monitoring()
        self.listener.stop()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    CodeTypingBot().run()
