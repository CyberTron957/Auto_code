import requests
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import pyautogui
import random
import time
import pyperclip
from pynput import keyboard
from pynput.keyboard import Controller, Key, Listener
import google.generativeai as genai
import platform
import logging
import traceback  # Import for detailed error logging
import json
import os
import datetime
from pathlib import Path
import tempfile
import uuid  # For generating unique user IDs


# Configure logging
logging.basicConfig(filename="code_typing_bot.log", level=logging.ERROR, 
                    format="%(asctime)s - %(levelname)s - %(message)s")

os_name = platform.system()
keyboard_controller = Controller()

class CodeTypingBot:

    def __init__(self):
        self.stop_typing = False
        self.previous_clipboard_content = "" 
        self.humantype = False
        self.speed_frame = None
        self.error_count = 0
        self.analytics = {} # For user analytics
        self.setup_ui()
        self.setup_keyboard_listener()
        self.os_name = platform.system() # get os name
        self.temp_dir = tempfile.gettempdir() # get temporary directory based on OS
        self.user_id = self.get_or_create_user_id()
        self.analytics_file_path = os.path.join(self.temp_dir, f"analytics_{self.user_id}.json")
        self.log_file_path = os.path.join(self.temp_dir, f"logs_{self.user_id}.txt")  # Use .txt for log files
        self.load_analytics()  # Load existing analytics data

        # Configure logging
        logging.basicConfig(filename=self.log_file_path,
                            level=logging.ERROR,
                            format="%(asctime)s - %(levelname)s - %(message)s")

        self.load_analytics()  # Load existing analytics data

        self.api_keys = [
            "REPLACE_WITH_YOUR_API_KEY",
            "REPLACE_WITH_YOUR_API_KEY",
            "REPLACE_WITH_YOUR_API_KEY",
            "REPLACE_WITH_YOUR_API_KEY",
            "REPLACE_WITH_YOUR_API_KEY",
            "REPLACE_WITH_YOUR_API_KEY",
            "REPLACE_WITH_YOUR_API_KEY",
            "REPLACE_WITH_YOUR_API_KEY",
            "REPLACE_WITH_YOUR_API_KEY",
            "REPLACE_WITH_YOUR_API_KEY",
            "REPLACE_WITH_YOUR_API_KEY"
        ]
        self.check_for_api_key_updates()  # Check for API key updates from the server

    def get_or_create_user_id(self): # Create a user id if does not exist and save it
        user_id_file = os.path.join(self.temp_dir, "user_id.txt") # Path to store the user ID

        try:
            with open(user_id_file, "r") as f:
                return f.read().strip()
        except FileNotFoundError:
            new_user_id = str(uuid.uuid4()) # create unique id
            with open(user_id_file, "w") as f:
                f.write(new_user_id)
            return new_user_id

    def load_analytics(self):
        try:
            with open(self.analytics_file_path, "r") as f:
                self.analytics = json.load(f)

                # Check if keys exist and create them if not
                if "model_usage" not in self.analytics:
                    self.analytics["model_usage"] = {}
                if "language_usage" not in self.analytics:
                    self.analytics["language_usage"] = {}
                if "usage_log" not in self.analytics:
                    self.analytics["usage_log"] = []  # Initialize if not present
                if "error_count" not in self.analytics:
                    self.analytics["error_count"] = 0

                # Load error_count after ensuring it exists (or is created)
                self.error_count = self.analytics["error_count"]

        except FileNotFoundError:
            self.analytics = {"model_usage": {}, "language_usage": {}, "usage_log": [], "error_count": 0} 


    def save_analytics_async(self):
        def save_in_background():
            try:
                with open(self.analytics_file_path, "w") as f:
                    json.dump(self.analytics, f, indent=4)
            except Exception as e:  # Handle potential errors during saving
                logging.error(f"Error saving analytics: {e}")


        threading.Thread(target=save_in_background, daemon=True).start() # daemon=True to stop the thread when the main program exits

    def upload_analytics_and_logs(self):
        opened_files = []  # Keep track of opened files
        try:
            files_to_upload = {}

            if os.path.exists(self.analytics_file_path):
                files_to_upload['analytics'] = (f'analytics_{self.user_id}.json', open(self.analytics_file_path, 'rb'))
                opened_files.append(files_to_upload['analytics'][1]) # Add the opened file object

            if os.path.exists(self.log_file_path):
                files_to_upload['logs'] = (f'logs_{self.user_id}.txt', open(self.log_file_path, 'rb'))
                opened_files.append(files_to_upload['logs'][1]) # Add the opened file object

            if files_to_upload:
                try:
                    response = requests.post("http://127.0.0.1:5100/upload", files=files_to_upload, timeout=10)
                    response.raise_for_status()
                    logging.info("Analytics and logs uploaded successfully")

                    # Remove/clear files after successful upload
                    if os.path.exists(self.analytics_file_path):
                        os.remove(self.analytics_file_path)
                    if os.path.exists(self.log_file_path):
                        with open(self.log_file_path, 'w'):  # Clear log file
                            pass

                except requests.exceptions.RequestException as e:
                    logging.error(f"Error uploading files: {e}")
                except Exception as e:
                    logging.exception(f"Error during upload: {e}")


        except Exception as e:
            logging.exception(f"Error in upload_analytics_and_logs: {e}")
        finally: # close all opened files
            for file in opened_files:
                file.close()






    def quit_program(self): # modified quit program to upload data
        self.upload_analytics_and_logs() # upload analytics before quitting
        self.save_analytics_async() # save before quitting
        self.stop_typing = True
        messagebox.showinfo("Info", "Program is closing")
        self.root.quit()
        self.root.destroy()     

    def check_for_api_key_updates(self):
        try:
            response = requests.get("http://127.0.0.1:5100/get_api_keys", timeout=10)
            response.raise_for_status()
            new_api_keys = response.json().get("api_keys", [])
            if new_api_keys:
                self.api_keys = new_api_keys
                logging.info("API keys updated successfully from the server.")
            else:
                logging.info("No new API keys found on the server.")
        except requests.exceptions.RequestException as e:
            logging.error(f"Error fetching API keys from server: {e}")
        except Exception as e:
            logging.exception(f"Unexpected error while updating API keys: {e}")

    def selectApi(self):
        return random.choice(self.api_keys)
    
    def setup_ui(self):
        self.root = tk.Tk()
        self.root.title("Code Typing Bot")
        self.root.geometry("450x570")

        self.model_var = tk.StringVar(value="gemini-1.5-flash")
        self.lang_var = tk.StringVar(value="python")
        self.checkbox_var = tk.IntVar()
        self.speed_var = tk.DoubleVar(value=0.15)  # Add this line


        self.create_widgets()
        
    def create_widgets(self):  # The missing function
        instructions= '''1.Open portal and copy the question(ctrl+c)
        2. Wait, the code will type by itself
        3. Press '~' to stop typing.

        *Quit and restart the program if any error'''
        report='''Report bugs at: https://github.com/CyberTron957/Auto_code'''

        ttk.Label(self.root, text="Select Model:").pack(pady=5)
        ttk.Combobox(self.root, textvariable=self.model_var, values=["gemini-1.5-flash", "gemini-1.5-pro"]).pack(pady=5)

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

        # ... (rest of your widget creation code)

    def toggle_human_typing(self): # Corrected and complete function
        if self.checkbox_var.get():
            self.speed_frame.pack(pady=5)
            self.speed_label.pack()
            self.speed_slider.pack()
            self.speed_labels.pack()
            self.humantype = True
        else:
            self.speed_frame.pack_forget()
            self.humantype = False



    def setup_keyboard_listener(self):  # Corrected definition
        listener = Listener(on_press=self.on_press)
        listener.start()

        
    def set_humantype(self):
        self.humantype = self.checkbox_var.get() == 1

    def fast_type(self, text):
        for char in text:
            if self.stop_typing:
                return
            if char == '\n':
                keyboard_controller.press(Key.enter)
                keyboard_controller.release(Key.enter)
            else:
                keyboard_controller.press(char)
                keyboard_controller.release(char)
            time.sleep(0.01)

    def type_text_human_like(self, text):
        speed_factor = self.speed_var.get()
        base_delay = 0  # Adjust this value to your preference
        
        for char in text:
            if self.stop_typing:
                return
            pyautogui.typewrite(char, 0.01)
            delay = speed_factor
            time.sleep(random.uniform(base_delay, delay))


    def remove_indents(self, text):
        return "\n".join(line.lstrip() for line in text.splitlines())

    # ... (other helper functions: set_humantype, fast_type, type_text_human_like, remove_indents)


    def monitor_clipboard_and_type(self):
        try:  # Outer try-except block to catch and log errors
            selected_api_key = self.selectApi()
            genai.configure(api_key=selected_api_key)

            # Log the selected API key
            logging.info(f"Using API key: {selected_api_key}")

            # Update analytics for model and language usage
            model_name = self.model_var.get()
            lang = self.lang_var.get()
            now = datetime.datetime.now()
            timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
            self.analytics["model_usage"][model_name] = self.analytics["model_usage"].get(model_name, 0) + 1
            self.analytics["language_usage"][lang] = self.analytics["language_usage"].get(lang, 0) + 1
            self.analytics["usage_log"].append({
                "timestamp": timestamp,
                "model": model_name,
                "language": lang,
                "api_key": selected_api_key  # Log the API key used
            })
            self.save_analytics_async() 

            model = genai.GenerativeModel(
                model_name=model_name,  # Using the variable directly
                system_instruction=f"Output ONLY {lang} code without comments or indentation. Add new lines where necessary.If and only if using java:Do not make the class public  and use Scanner for taking input " 
            )
            # ... (rest of the monitoring logic)
            pyperclip.copy("")
            while not self.stop_typing:
                current_clipboard_content = pyperclip.paste()
                if current_clipboard_content != self.previous_clipboard_content:
                    try:
                        time.sleep(0.5)
                        keyboard_controller.press(Key.tab)
                        keyboard_controller.release(Key.tab)
                        response = model.generate_content(current_clipboard_content)
                        no_indent_text = self.remove_indents(response.text)
                        time.sleep(0.5)
                        if os_name == 'Darwin':  # macOS
                            modifier_key = 'command'
                        else:  
                            modifier_key = 'ctrl'
                        pyautogui.hotkey(modifier_key, 'a')  
                        time.sleep(2)
                        if self.humantype:
                            self.type_text_human_like(no_indent_text)
                        else:
                            self.fast_type(no_indent_text)  

                        time.sleep(0.5)

                        if os_name == 'Darwin':  # macOS
                            pyautogui.hotkey('command', 'shift', 'down')
                        else:  # Windows and Linux
                            with keyboard.pressed(Key.ctrl):
                                with keyboard.pressed(Key.shift):
                                    keyboard.press(Key.end)
                                    keyboard.release(Key.end)
                                    
                        time.sleep(0.5)
                        pyautogui.press('backspace') 
                        
                        self.previous_clipboard_content = current_clipboard_content
                    except Exception as e:
                        messagebox.showerror("Error", f"An error occurred: {str(e)}")
                time.sleep(1)

        except Exception as e:
            logging.error(f"Error in monitor_clipboard_and_type: {str(e)}")
            logging.error(traceback.format_exc())
            messagebox.showerror("Error", f"An error occurred: {str(e)}. Restarting...")
            self.error_count += 1  # Increment error count
            self.save_analytics_async()     # Save analytics after error
            self.root.after(1000, self.restart_monitoring)

    def restart_monitoring(self):
        self.stop_typing = True # Ensure previous thread stops
        self.previous_clipboard_content = "" # Reset clipboard content
        self.start_monitoring()


    def start_monitoring(self):
        self.stop_typing = False
        monitor_thread = threading.Thread(target=self.monitor_clipboard_and_type)
        monitor_thread.daemon = True
        monitor_thread.start()
        messagebox.showinfo("Info", "You can now copy question")

    def stop_typing_text(self):
        self.upload_analytics_and_logs() # call upload here
        self.stop_typing = True
        time.sleep(1)
        self.stop_typing = False

        
    def on_press(self, key):
        try:
            if key.char == '~':
                self.stop_typing_text()
        except AttributeError:
            pass

    def run(self):
        self.root.mainloop()

    # ... (stop_typing_text, on_press, run remain the same)

if __name__ == "__main__":
    try:
        bot = CodeTypingBot()
        bot.run()
    except Exception as e: # Global exception handler
         logging.exception(f"A fatal error occurred: {e}") 
         messagebox.showerror("Fatal Error", f"A fatal error occurred: {e}. Please check the log file.")