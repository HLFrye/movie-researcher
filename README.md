# Chainlit App

A simple Python project scaffold using [Chainlit](https://www.chainlit.io/) for a conversational UI. This app is designed to be easily extensible and accessible from your local network.

## Features

- Modern Python project structure
- Chainlit-powered chat UI
- Customizable UI (logo, translations, etc.)
- Ready for local or network deployment

## Project Structure

```
project/
├── src/
│   ├── main.py
│   └── ui.py
├── .chainlit/
│   ├── config.toml
│   └── translations/
│       └── en-US.json
├── requirements.txt
├── pyproject.toml
└── README.md
```

## Setup

1. **Clone the repository:**
   ```bash
   git clone <your-repo-url>
   cd project
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

To start the Chainlit app and make it accessible on your local network:

```bash
chainlit run src/main.py --host 0.0.0.0
```

Then, open your browser and navigate to:

```
http://<your-server-ip>:8501
```

Replace `<your-server-ip>` with the IP address of the machine running the app.

## Customization

- **Logo:** Place your logo file in the project directory and set its path in `.chainlit/config.toml`.
- **Translations:** Edit files in `.chainlit/translations/` to customize UI text.

## License

MIT License

---

Built with