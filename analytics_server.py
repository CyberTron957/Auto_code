from flask import Flask, request, jsonify
import os
import json
import logging
from collections import Counter
from datetime import datetime

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
USER_DATA_FILE = os.path.join(app.root_path, "user_data.json")

# Configure logging
logging.basicConfig(filename='server_errors.log', level=logging.ERROR,
                    format='%(asctime)s - %(levelname)s - %(message)s')


def load_user_data():
    try:
        with open(USER_DATA_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            "total_users": 0,
            "total_errors": 0,
            "os_usage": {},         # Use dictionaries for counters
            "language_usage": {},    # Initialize as empty dictionaries
            "model_usage": {},
            "hourly_traffic": {}
        }


def update_counter(data, key, value):  # Helper function to update counters
    data[key] = data.get(key, 0) + value

def save_user_data(user_data): # add error handling and logging
    try:
        with open(USER_DATA_FILE, "w") as f:
            json.dump(user_data, f, indent=4)
    except Exception as e:
        logging.exception(f"Error saving user data: {e}")




@app.route('/upload', methods=['POST'])
def upload_file():
    try:
        user_data = load_user_data()
        received_files = {}

        for file_key, file_data in request.files.items():
            if file_data.filename != "":
                try:
                    file_type, user_id_with_ext = file_data.filename.split("_", 1) # Split only once
                    user_id, ext = user_id_with_ext.rsplit(".",1)


                except ValueError: # Handle incorrect file names
                    return jsonify({"error": "File name not following 'filetype_userid.ext' convention"}), 400


                user_uploads_dir = os.path.join(UPLOAD_FOLDER, user_id)
                os.makedirs(user_uploads_dir, exist_ok=True)

                file_path = os.path.join(user_uploads_dir, file_data.filename)


                try: # handle file saving exceptions
                    file_data.save(file_path)
                    received_files[file_key] = "saved"

                except Exception as e:
                    logging.error(f"Error saving {file_data.filename}: {str(e)}")
                    return jsonify({"error": f"Error saving {file_data.filename} to disk"}),500 # Let client know

                if file_type == 'analytics':

                    try:
                        with open(file_path, 'r') as f:
                            analytics_data = json.load(f)

                            update_counter(user_data, "total_errors", analytics_data.get("error_count", 0))

                            for log_entry in analytics_data.get("usage_log", []):
                                timestamp_str = log_entry.get("timestamp")
                                if timestamp_str:
                                    try:
                                        timestamp = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S").strftime("%H") # convert to hour string
                                        update_counter(user_data["hourly_traffic"], timestamp, 1)

                                    except ValueError:
                                        logging.error(f"Invalid timestamp format: {timestamp_str}")

                                update_counter(user_data["language_usage"], log_entry.get("language", "unknown"), 1)

                                update_counter(user_data["model_usage"], log_entry.get("model", "unknown"), 1)
                                update_counter(user_data['os_usage'], platform.system(), 1)


                    except Exception as e:
                         logging.error(f"Error processing analytics file: {str(e)}")



                if user_id not in user_data.get("users", {}): # check if inside 'users' or not
                      user_data["users"] = user_data.get("users", {}) # Handle if no "users" key
                      user_data["users"][user_id] = 1
                      user_data["total_users"] = user_data.get("total_users",0) + 1


        save_user_data(user_data)

        if received_files:  # Respond only if files were received and processed
            return jsonify({
                "message": "Files uploaded successfully", 
                "files": received_files, 
                "total_users": user_data['total_users']
            }), 201 # Use 201 Created status code
        else:
            return jsonify({'error': 'No files received or processed'}), 400


    except Exception as e:
        logging.exception(f"Error in /upload route: {e}") # Catch and log top-level errors
        return jsonify({'error': 'Internal server error'}), 500



if __name__ == '__main__':

    app.run(debug=True, host='0.0.0.0', port=5100)