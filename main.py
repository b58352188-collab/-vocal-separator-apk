import threading
import time
import webbrowser
from app import app

def run_server():
    app.run(host="127.0.0.1", port=5000, threaded=True, use_reloader=False)

if __name__ == "__main__":
    threading.Thread(target=run_server, daemon=True).start()
    time.sleep(2)
    webbrowser.open("http://127.0.0.1:5000")
    while True:
        time.sleep(10)
