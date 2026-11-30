# Selenium Automation Test Cases

| ID | Module | Scenario | Expected automated result | Script |
|---|---|---|---|---|
| AT-01 | Login | Sign in with the first account in the credential JSON. | Home page loads and header greets the account by first name. | `test_valid_login_shows_signed_in_user` |
| AT-02 | Login | Sign in with the registered email and a wrong password. | Login remains open and displays an incorrect-credentials message. | `test_invalid_password_shows_error` |
| AT-03 | Orders and Purchases | Sign in, add the first product, fill shipping details, and place the sample order. | Order confirmation page displays the order confirmation and order details. | `test_purchase_item_and_complete_checkout` |

Each test captures a browser screenshot in `automation/artifacts/` when it finishes. Rerun with the API freshly restarted before collecting screenshots so the in-memory product stock starts from its original values.
