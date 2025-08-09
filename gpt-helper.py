import sys
import json
import requests
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QWidget,
                             QTextEdit, QLineEdit, QPushButton, QLabel,
                             QHBoxLayout, QStatusBar)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QTextCursor

class APIWorker(QThread):
    """
    A QThread subclass to handle API requests in a separate thread,
    preventing the UI from freezing.
    """
    response_received = pyqtSignal(str) # Signal emitted when a successful response is received
    error_occurred = pyqtSignal(str)    # Signal emitted when an error occurs

    def __init__(self, api_key, query):
        """
        Initializes the APIWorker with the API key and the user's query.
        """
        super().__init__()
        self.api_key = api_key
        self.query = query

    def run(self):
        """
        This method is executed when the thread starts.
        It makes the API call to OpenAI with the specified model and query.
        """
        try:
            # Headers for the API request
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"  # Specify content type as JSON
            }

            # Payload for the chat completion request
            payload = {
                "model": "gpt-4", # Using the gpt-4 model
                "messages": [
                    {
                        "role": "system",
                        "content": ("You are a PHP Wordpress expert. Provide detailed explanations with: "
                                    "1. Concept definition 2. Syntax 3. Practical example "
                                    "4. Common use cases 5. Best practices. Format with markdown.")
                    },
                    {
                        "role": "user",
                        "content": f"Explain: {self.query}"
                    }
                ],
                "temperature": 0.7,  # Controls randomness of the output
                "max_tokens": 1500   # Maximum number of tokens to generate
            }

            # Make the POST request to the OpenAI API endpoint
            response = requests.post(
                "https://api.openai.com/v1/chat/completions", # Corrected API endpoint for OpenAI
                headers=headers,
                json=payload,
                timeout=45 # Timeout for the request in seconds
            )

            # Raise an HTTPError for bad responses (4xx or 5xx)
            response.raise_for_status()
            result = response.json()
            # Extract the content from the API response
            content = result['choices'][0]['message']['content']
            self.response_received.emit(content) # Emit the successful response

        except requests.exceptions.RequestException as e:
            # Handle request-specific errors (e.g., network issues, HTTP errors)
            error_msg = self._format_error(e)
            self.error_occurred.emit(error_msg)
        except Exception as e:
            # Handle any other unexpected errors
            self.error_occurred.emit(f"Unexpected error: {str(e)}")

    def _format_error(self, e):
        """
        Helper method to format error messages from requests.exceptions.RequestException.
        """
        if hasattr(e, 'response') and e.response:
            try:
                error_data = e.response.json()
                # Check if 'error' key exists and then 'message' within it
                if 'error' in error_data and 'message' in error_data['error']:
                    return (f"API Error {e.response.status_code}: "
                            f"{error_data['error']['message']}")
                else:
                    return f"API Error {e.response.status_code}: Unknown error response format"
            except json.JSONDecodeError:
                return f"HTTP Error {e.response.status_code}: Could not parse error response"
            except Exception as inner_e:
                return f"HTTP Error {e.response.status_code}: Error processing error response ({inner_e})"
        return f"Network Error: {str(e)}"

class WordpressHelperWindow(QMainWindow):
    """
    The main application window for the Wordpress Expert Helper.
    """
    def __init__(self):
        """
        Initializes the main window, loads the API key, and sets up the UI and connections.
        """
        super().__init__()
        self.api_key = self._load_api_key() # Load the API key
        self.setup_ui()                     # Set up the user interface
        self.setup_connections()            # Set up signal-slot connections

    def setup_ui(self):
        """
        Sets up the graphical user interface elements of the application.
        """
        self.setWindowTitle("Wordpress Expert Helper")
        self.resize(900, 700) # Set initial window size

        # Central Widget to hold all other widgets
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main vertical layout for the central widget
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        # Title label for the application
        title = QLabel("Wordpress Concept Explorer")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title)

        # Horizontal layout for the input field and search button
        input_layout = QHBoxLayout()

        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Enter Wordpress concept (e.g., 'wp_query', 'add_action', 'shortcode')...")
        self.input_field.setFont(QFont("Arial", 12))
        input_layout.addWidget(self.input_field, stretch=4) # Give more space to input field

        self.search_btn = QPushButton("Explain")
        self.search_btn.setFont(QFont("Arial", 12))
        self.search_btn.setFixedWidth(100) # Fixed width for the button
        input_layout.addWidget(self.search_btn)

        main_layout.addLayout(input_layout)

        # Text area to display the API response
        self.output_area = QTextEdit()
        self.output_area.setReadOnly(True) # Make it read-only
        self.output_area.setFont(QFont("Consolas", 11)) # Monospace font for code snippets
        self.output_area.setStyleSheet("""
            QTextEdit {
                background-color: #f8f9fa; /* Light grey background */
                border: 1px solid #ddd;    /* Light grey border */
                border-radius: 4px;        /* Rounded corners */
                padding: 10px;             /* Inner padding */
            }
        """)
        main_layout.addWidget(self.output_area, stretch=1) # Allow output area to expand

        # Status bar to show messages to the user
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready") # Initial status message

        # Apply global stylesheet for buttons and line edits
        self.setStyleSheet("""
            QPushButton {
                background-color: #4a6fa5; /* Blue background */
                color: white;              /* White text */
                border: none;              /* No border */
                padding: 8px;              /* Padding */
                border-radius: 4px;        /* Rounded corners */
            }
            QPushButton:hover {
                background-color: #3a5a8f; /* Darker blue on hover */
            }
            QPushButton:disabled {
                background-color: #cccccc; /* Grey when disabled */
            }
            QLineEdit {
                padding: 8px;              /* Padding */
                border: 1px solid #ddd;    /* Light grey border */
                border-radius: 4px;        /* Rounded corners */
            }
        """)

    def setup_connections(self):
        """
        Connects UI signals to their respective slots (event handlers).
        """
        self.search_btn.clicked.connect(self.fetch_explanation) # Button click
        self.input_field.returnPressed.connect(self.fetch_explanation) # Enter key in input field

    def fetch_explanation(self):
        """
        Initiates the process of fetching an explanation from the API.
        Disables the button, clears output, and starts the API worker thread.
        """
        query = self.input_field.text().strip()
        if not query:
            self.status_bar.showMessage("Please enter a Wordpress concept")
            return

        self.search_btn.setEnabled(False) # Disable button to prevent multiple requests
        self.status_bar.showMessage("Fetching explanation...")
        self.output_area.clear() # Clear previous output

        # Create and start the API worker thread
        self.worker = APIWorker(self.api_key, query)
        self.worker.response_received.connect(self.display_response) # Connect success signal
        self.worker.error_occurred.connect(self.display_error)       # Connect error signal
        self.worker.finished.connect(self.query_completed)           # Connect thread finished signal
        self.worker.start()

    def display_response(self, response):
        """
        Displays the markdown-formatted API response in the output area.
        """
        self.output_area.setMarkdown(response)
        # Move cursor to the start of the document for better viewing
        self.output_area.moveCursor(QTextCursor.Start)

    def display_error(self, error):
        """
        Displays an error message in the output area and status bar.
        """
        self.output_area.setPlainText(f"Error: {error}")
        self.status_bar.showMessage("Error occurred")

    def query_completed(self):
        """
        Called when the API worker thread finishes, re-enables the button
        and updates the status bar.
        """
        self.search_btn.setEnabled(True) # Re-enable the button
        if "Error" not in self.status_bar.currentMessage():
            self.status_bar.showMessage("Done", 3000) # Show "Done" for 3 seconds

    def _load_api_key(self):
        """
        Loads the API key. In a real application, this should be loaded
        from a secure source (e.g., environment variable, config file).
        """
        # The API key has been updated as requested.
        return ""

if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Set application style for a more modern look
    app.setStyle('Fusion')

    window = WordpressHelperWindow()
    window.show() # Display the main window
    sys.exit(app.exec_()) # Start the application event loop
