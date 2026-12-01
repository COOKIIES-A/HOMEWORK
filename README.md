# ASSIGNMATE AI

ASSIGNMATE AI is a professional Streamlit application for assignment solving, image analysis, AI chat, web-informed answers, and natural writing.

## Features

- Persistent SQLite conversations and assignment records
- Real OpenAI text and vision requests
- Photo upload and camera capture
- Text assignment solving
- Humanize My Work with selectable style and length
- Optional Tavily web search
- TXT and PDF downloads
- Conversation search, rename, clear, and delete

## Local setup

1. Install Python 3.11 or a compatible Python 3.10+ release.
2. From the project directory, create and activate a virtual environment.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env`.
5. Set `OPENAI_API_KEY` to a valid key.
6. Set `OPENAI_MODEL` to a vision-capable supported model, such as `gpt-4o-mini`.
7. Optionally set `TAVILY_API_KEY` for current-information searches.
8. Start the app:

   ```bash
   streamlit run app.py
   ```

## Configuration

| Variable | Required | Purpose |
|---|---|---|
| `OPENAI_API_KEY` | Yes | Authenticates the official OpenAI SDK |
| `OPENAI_MODEL` | Yes | Model used for chat and vision |
| `TAVILY_API_KEY` | Optional | Enables internet search |
| `MAX_IMAGE_SIZE_MB` | Optional | Maximum uploaded image size; default 10 MB |

Never commit `.env`, API keys, database files, or uploaded assignment images.

## Testing

Run the local test suite:

```bash
python -m unittest discover -s tests -v
```

Testing OpenAI live features requires valid API credentials and may use account quota.

## Streamlit Community Cloud deployment

1. Create a GitHub repository.
2. Commit the project files except `.env`, `assignmate.db`, and `uploads/*`.
3. Push the repository to GitHub.
4. Open Streamlit Community Cloud and select **Deploy an app**.
5. Choose the repository and set the main file to `app.py`.
6. In **Advanced settings > Secrets**, add:

   ```toml
   OPENAI_API_KEY="your_key"
   OPENAI_MODEL="gpt-4o-mini"
   TAVILY_API_KEY=""
   ```

7. Deploy and open the public URL.

The application will display configuration errors if credentials are missing or a model is not available to the account.
