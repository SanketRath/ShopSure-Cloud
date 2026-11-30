# ShopSure Selenium UI Automation

This suite automates three browser checks:

1. Valid login greets the user on the home page.
2. An incorrect password is rejected with a visible error.
3. A signed-in user adds a product and completes the sample checkout.

The test account is read from `backend\data\credentials.json`; no password is embedded in the test code. The suite uses the first account record. The later Ayush-Test and Aarya-Test records currently share an ID, so the backend overwrites the earlier record when loading credentials.

## Setup and run (PowerShell)

Keep the API and frontend running in separate terminals:

```powershell
# Terminal 1: from the ShopSure project root
cd backend
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

```powershell
# Terminal 2: from the ShopSure project root
cd frontend
npm run dev
```

In a third terminal, install dependencies and run Selenium from the backend directory:

```powershell
# Start at the ShopSure project root
cd backend
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m pytest automation -v
```

Google Chrome must be installed. Selenium 4 uses Selenium Manager to locate or obtain a compatible ChromeDriver. Set `SHOP_SURE_HEADLESS=0` to show the browser while tests run. Screenshots are saved to `backend\automation\artifacts\`.

The purchase test creates a sample order and reduces in-memory stock. Restart the API before another run to reset the in-memory order and stock data.
