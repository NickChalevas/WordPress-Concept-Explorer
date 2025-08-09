# 🖥️ WordPress Concept Explorer

![Python Version](https://img.shields.io/badge/python-3.7%2B-blue)
![PyQt5](https://img.shields.io/badge/PyQt5-5.15%2B-green)
![OpenAI GPT-4](https://img.shields.io/badge/OpenAI-GPT--4-purple)

A modern desktop application that provides detailed explanations of WordPress concepts using OpenAI's GPT-4 API. Features a sleek dark interface with responsive design.

![Application Screenshot Concept](https://via.placeholder.com/800x500/1e1e2e/ffffff?text=WordPress+Concept+Explorer+Dark+Theme)

## ✨ Features
- **AI-Powered Explanations**: Get comprehensive WordPress concept breakdowns
- **Modern Dark UI**: Sleek interface with comfortable viewing
- **Threaded Operations**: Non-blocking API requests
- **Error Handling**: Clear error messages and status updates
- **Markdown Support**: Formatted responses with code snippets

## ⚙️ Installation
1. Clone the repository:
```bash
git clone https://github.com/yourusername/wordpress-concept-explorer.git
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Launch the application:
```bash
python audiotextbot.py
```

## 🚀 Usage
1. Enter any WordPress concept in the search field (e.g., `wp_query`, `add_action`)
2. Click "Explain" or press Enter
3. View formatted explanation in the output panel

## 🔧 Configuration
Replace the API key in `_load_api_key()` method with your OpenAI key:
```python
def _load_api_key(self):
    return "your_openai_api_key_here"
```

## 📂 File Structure
```
.
├── audiotextbot.py    # Main application script
├── README.md          # This documentation
└── requirements.txt   # Dependencies
```

## 📝 Requirements
```txt
PyQt5==5.15.9
requests==2.31.0
```

## 🧠 How It Works
The application uses:
1. **PyQt5** for the GUI interface
2. **QThread** for background API processing
3. **OpenAI Chat Completions API** for generating explanations
4. **Markdown rendering** for formatted output

```mermaid
graph TD
    A[User Input] --> B[API Request]
    B --> C[OpenAI GPT-4]
    C --> D[Markdown Response]
    D --> E[UI Display]
```

## ⚠️ Important Notes
- Requires an active OpenAI API key with GPT-4 access
- Internet connection is required for API requests
- Responses may take 10-30 seconds depending on query complexity
