from playwright.sync_api import sync_playwright
print('Playwright imported successfully')
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    print('Browser launched successfully')
    browser.close()
