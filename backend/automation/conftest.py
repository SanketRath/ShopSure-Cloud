import json
import os
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait


PROJECT_ROOT = Path(__file__).resolve().parents[2]
AUTOMATION_DIR = Path(__file__).resolve().parent
ARTIFACTS_DIR = Path(os.getenv("SHOP_SURE_ARTIFACTS", AUTOMATION_DIR / "artifacts"))


@pytest.fixture(scope="session")
def base_url():
    return os.getenv("SHOP_SURE_BASE_URL", "http://localhost:5173").rstrip("/")


@pytest.fixture(scope="session")
def test_account():
    credentials_path = Path(os.getenv(
        "SHOP_SURE_CREDENTIALS_FILE",
        PROJECT_ROOT / "backend" / "data" / "credentials.json",
    ))
    records = json.loads(credentials_path.read_text(encoding="utf-8"))
    if not records:
        pytest.fail(f"No test accounts found in {credentials_path}")

    # The current file contains duplicate IDs on later rows. The first record
    # has a unique ID and remains available after the API loads credentials.
    account = records[0]
    return {"name": account["name"], "email": account["email"], "password": account["password"]}


@pytest.fixture
def driver(request):
    options = Options()
    if os.getenv("SHOP_SURE_HEADLESS", "1") == "1":
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,1000")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    browser = webdriver.Chrome(options=options)
    browser.implicitly_wait(0)
    try:
        yield browser
    finally:
        ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
        safe_name = request.node.name.replace("/", "_").replace("\\", "_")
        try:
            browser.save_screenshot(str(ARTIFACTS_DIR / f"{safe_name}.png"))
        finally:
            browser.quit()


@pytest.fixture
def wait(driver):
    return WebDriverWait(driver, 12)
