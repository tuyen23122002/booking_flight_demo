# Welcome to UI VA-Cellphones! 🚀🤖

## How to Use

### 1. **Enable Debug Mode**
Debug mode allows you to see a step-by-step log of the bot's processing. To enable debug mode, simply toggle it in the bot's settings.

### 2. **Trigger an Intent Manually**
If you need to manually trigger an intent, you can do so by setting the `trigger_intent` option in the bot's settings.

## How to Run

### 1. **Run the CSKH Backend**
Before running the UI, make sure to start the CSKH backend.

```bash
comet run --app app.main:app -p 8001
```

### 2. **Get Your API Key from CSKH Backend**

- **Create an API Key**: If you don't have an API key, create one by using the `/api/apikeys` endpoint with a `POST` request:

  ```json
  {
    "name": "chainlit"
  }
  ```

- **Retrieve an API Key**: If you already have an API key, retrieve it with one of the following:
  - `/api/apikeys/{apikey_id}` (using `GET`), if you know the `apikey_id`.
  - `/api/apikeys` (using `GET`), to get all API keys and find the key with the name "chainlit".

### 3. **Navigate to the UI Folder**
To run the UI, navigate to the `ui` folder:

```bash
cd ui
```

### 4. **Install Dependencies**
Install the required dependencies by running:

```bash
pip install -r requirements.txt
```

### 5. **Set Up Environment Variables**
Create a copy of the `template.env` file and rename it to `.env`. Update the default values in the `.env` file as needed.

```bash
cp template.env .env
```

### 6. **Run the UI**
Finally, run the UI with the following command:

```bash
chainlit run app.py --host 0.0.0.0 --port 8000
```

