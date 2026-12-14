"""End-to-end check against a disposable Compose instance in CI."""

from playwright.sync_api import expect, sync_playwright

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="chrome")
    page = browser.new_page(locale="ru-RU")
    page.goto("http://127.0.0.1:8039/")
    page.locator(".slot").first.click()
    page.locator('[name="title"]').fill("Алгоритмы")
    page.locator(".submit").click()
    expect(page.locator(".entry")).to_contain_text("Алгоритмы")
    page.locator('[name="title"]').fill("Вторая заявка")
    page.locator(".submit").click()
    expect(page.get_by_role("status")).to_contain_text("уже занято")
    expect(page.locator(".entry")).to_have_count(1)
    page.locator("#next").click()
    expect(page.locator("#items")).to_contain_text("пока нет занятий")
    page.locator("#back").click()
    expect(page.locator(".entry")).to_have_count(1)
    page.screenshot(path="schedule.png", full_page=True)
    browser.close()
