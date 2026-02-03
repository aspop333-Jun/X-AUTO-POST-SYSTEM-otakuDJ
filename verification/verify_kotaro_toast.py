import time
from playwright.sync_api import sync_playwright, expect

def run(playwright):
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context()
    page = context.new_page()

    # Mock the Kotaro API
    page.route("http://localhost:8000/generate", lambda route: route.fulfill(
        status=200,
        content_type="application/json",
        body='''{
            "success": true,
            "version": "4.2",
            "pattern": {
                "id": "P01",
                "name": "VerificationPattern",
                "attack": "Trigger",
                "bone": "Bone",
                "sub_ranking": ["A", "B", "C", "D"],
                "mods": "normal"
            },
            "element_scores": {"A": 5, "B": 4, "C": 3, "D": 2, "E": 1},
            "base_scores": {"A": 4, "B": 3, "C": 2, "D": 1, "E": 0},
            "flags": ["casual_moment"],
            "comments": ["Generated Comment"]
        }'''
    ))

    # Go to home
    print("Navigating to home...")
    try:
        page.goto("http://localhost:3000", timeout=30000)
    except Exception as e:
        print(f"Failed to load page: {e}")
        time.sleep(2)
        page.goto("http://localhost:3000")

    # Check page loaded
    print("Checking Dashboard...")
    try:
        expect(page.get_by_text("Dashboard")).to_be_visible(timeout=10000)
    except:
        print("Dashboard text not found. Page content:")
        print(page.content())
        raise

    # 1. Fill Event Info
    print("Filling Event Info...")
    # Click "手動で入力・編集"
    page.get_by_text("手動で入力・編集").click()

    # Fill Event Name JP (Placeholder: 東京ゲームショウ2025)
    # Use exact=True to distinguish from textarea example
    page.get_by_placeholder("東京ゲームショウ2025", exact=True).fill("Test Event")

    # Click Confirm
    page.get_by_text("イベント情報を確定").click()

    # Verify Event Info Set (Look for "イベント情報設定済み")
    expect(page.get_by_text("イベント情報設定済み")).to_be_visible()


    # 2. Upload file
    print("Uploading file...")
    # Now DropZone should be enabled and input visible/attached
    page.locator('input[type="file"]').set_input_files("verification/test_image.jpg")

    # Wait for queue item
    print("Waiting for queue item...")
    # Wait for the "Edit" button to appear (which implies queue item is rendered)
    page.wait_for_selector("button[title='Edit']", timeout=5000)

    # Click Edit on the first queue item
    edit_btn = page.locator("button[title='Edit']").first
    edit_btn.click()

    print("Clicked Edit, waiting for Editor...")
    # Wait for "🐯 AI" button
    ai_btn = page.locator("button", has_text="AI")
    expect(ai_btn).to_be_visible(timeout=10000)

    # Check if auto-generation starts
    print("Waiting for generation result...")

    try:
        expect(page.get_by_text("表情: VerificationPattern")).to_be_visible(timeout=10000)
        print("Toast verification successful!")
    except Exception as e:
        print("Toast not found automatically, clicking button...")
        ai_btn.click()
        expect(page.get_by_text("表情: VerificationPattern")).to_be_visible(timeout=10000)

    # Verify Visualization
    print("Verifying Visualization...")
    # Specific check for the header span
    expect(page.get_by_text("(P01: VerificationPattern)")).to_be_visible()

    # Click the header button to expand
    print("Expanding visualization...")
    # Button contains "スコアリング詳細"
    # Using locator with has_text to be safe
    page.locator("button", has_text="スコアリング詳細").click()

    expect(page.get_by_text("🎯 V3.0 要素スコア (A-E)")).to_be_visible()

    # Take screenshot
    print("Taking screenshot...")
    page.screenshot(path="verification/kotaro_toast.png")

    browser.close()

with sync_playwright() as playwright:
    run(playwright)
