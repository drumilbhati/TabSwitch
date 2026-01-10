# Contest Tab Switch Detector

This system helps organizers monitor participant activity during a programming contest to detect the use of unauthorized AI tools or other applications.

## Components

1.  **Server (`server.py`):** A central registry that stores participant details and activity logs. It also serves an Admin Dashboard.
2.  **Client (`client.py`):** A script run by participants that logs their active window/application and sends it to the server.

## Setup (For Admin)

1.  **Install Dependencies:**
    A virtual environment has been set up for you in `venv`. If you need to reinstall or set up elsewhere:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    ```

2.  **Start the Server:**
    The `run_server.sh` script automatically uses the virtual environment.
    ```bash
    ./run_server.sh
    ```

3.  **Access Dashboard:**
    Open your browser and go to: [http://localhost:8000](http://localhost:8000)

## Instructions for Participants

Distribute the `client.py` script and `requirements.txt` to participants.

1.  **Install Dependencies (using venv):**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    ```
    *Note: On macOS, this installs `pyobjc` libraries required for window detection.*

2.  **Register:**
    Make sure the virtual environment is active (`source venv/bin/activate`), then:
    ```bash
    python3 client.py --register
    ```
    Enter your Full Name, Roll No, Clan Name, and Team Leader Name when prompted.

3.  **Start Monitoring:**
    Before the contest starts, run:
    ```bash
    python3 client.py --start
    ```
    Keep this running in the background.

4.  **Stop:**
    After the contest, press `Ctrl+C` in the terminal to stop monitoring.

## Notes on Detection

-   **macOS:** Uses `AppKit` and `Quartz` to detect the frontmost application and its window title.
-   **AI Tool Detection:** The admin dashboard highlights logs containing keywords like "ChatGPT", "Claude", "OpenAI", or "Copilot" in red.