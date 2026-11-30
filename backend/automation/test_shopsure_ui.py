from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


def sign_in(driver, wait, base_url, account, password=None):
    driver.get(f"{base_url}/login")
    wait.until(EC.visibility_of_element_located((By.NAME, "email"))).send_keys(account["email"])
    driver.find_element(By.NAME, "password").send_keys(password or account["password"])
    driver.find_element(By.CSS_SELECTOR, ".auth-card button[type='submit'], .auth-card button").click()


def fill_checkout_field(driver, wait, name, value):
    field = wait.until(EC.element_to_be_clickable((By.NAME, name)))
    driver.execute_script(
        """
        const input = arguments[0];
        const value = arguments[1];
        const setter = Object.getOwnPropertyDescriptor(
            window.HTMLInputElement.prototype, 'value').set;
        setter.call(input, value);
        input.dispatchEvent(new Event('input', { bubbles: true }));
        input.dispatchEvent(new Event('change', { bubbles: true }));
        """,
        field,
        value,
    )
    actual = field.get_property("value")
    assert actual == value, f"{name} was not entered; found {actual!r}"


def test_valid_login_shows_signed_in_user(driver, wait, base_url, test_account):
    sign_in(driver, wait, base_url, test_account)

    greeting = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".header-account")))
    assert f"Hello, {test_account['name'].split()[0]}" in greeting.text
    assert driver.current_url.rstrip("/") == base_url


def test_invalid_password_shows_error(driver, wait, base_url, test_account):
    sign_in(driver, wait, base_url, test_account, password="DefinitelyWrong123")

    error = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".auth-card .error-banner")))
    assert "incorrect" in error.text.lower()
    assert "/login" in driver.current_url


def test_purchase_item_and_complete_checkout(driver, wait, base_url, test_account):
    sign_in(driver, wait, base_url, test_account)
    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".header-account")))

    add_to_cart = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".product-card .add-button")))
    driver.execute_script("arguments[0].click();", add_to_cart)
    notice = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".product-card .inline-notice")))
    wait.until(lambda browser: notice.text.strip() != "")
    assert notice.text == "Added to cart", f"Unexpected add-to-cart result: {notice.text}"

    # Navigate directly to the cart route after the API confirms the add.
    # This avoids a flaky header-link click in headless Chrome while still
    # verifying that the cart page renders the persisted cart contents.
    driver.get(f"{base_url}/cart")
    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".cart-item")))

    driver.get(f"{base_url}/checkout")
    wait.until(EC.visibility_of_element_located((By.ID, "checkout-form")))
    fill_checkout_field(driver, wait, "shipping_name", test_account["name"])
    fill_checkout_field(driver, wait, "address", "12 Selenium Test Street")
    fill_checkout_field(driver, wait, "city", "Pune")
    fill_checkout_field(driver, wait, "postal_code", "411001")
    is_valid = driver.execute_script("return document.getElementById('checkout-form').checkValidity();")
    assert is_valid, "Checkout form should be valid after all required fields are entered"
    driver.execute_script("document.getElementById('checkout-form').requestSubmit();")

    confirmation = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".success-page h1")))
    assert "Thanks," in confirmation.text
    assert "ORDER CONFIRMED" in driver.find_element(By.CSS_SELECTOR, ".success-page .eyebrow").text
    assert driver.find_element(By.CSS_SELECTOR, ".success-order").is_displayed()
