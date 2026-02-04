from playwright.sync_api import sync_playwright, expect
import os

def test_kotaro_toast(page):
    # 1. Arrange: Go to Dashboard
    page.goto("http://localhost:3000")

    # 2. Setup Event Info
    # Click "手動で入力・編集"
    page.get_by_text("手動で入力・編集").click()
    # Fill Event Name
    page.locator("input[placeholder='東京ゲームショウ2025']").fill("Test Event")
    # Confirm
    page.get_by_role("button", name="イベント情報を確定").click()

    # 3. Upload Image
    # Get the file input inside DropZone
    file_input = page.locator("input[type='file']")
    # Upload test image
    test_image_path = os.path.abspath("test_images/test.png")
    file_input.set_input_files(test_image_path)

    # 4. Wait for Queue Item and Edit
    # Queue item should appear.
    page.locator(".group").first.hover()
    # Click Edit button (title="Edit")
    page.get_by_title("Edit").click()

    # 5. Mock API
    def handle_generate(route):
        route.fulfill(
            status=200,
            content_type="application/json",
            body='''{
                "success": true,
                "version": "4.2",
                "pattern": {
                    "id": "P01",
                    "name": "余韻 (Soft)",
                    "attack": "瞳の奥に惹かれる",
                    "trigger": "瞳の奥に惹かれる",
                    "sub_ranking": ["A", "B", "C", "D"],
                    "bone": "感情余韻",
                    "mods": "normal"
                },
                "element_scores": {"A": 4, "B": 3, "C": 2, "D": 1, "E": 0},
                "base_scores": {"A": 4, "B": 3, "C": 2, "D": 1, "E": 0},
                "flags": [],
                "comments": ["This is a test comment"]
            }'''
        )

    page.route("http://localhost:8000/generate", handle_generate)

    # 6. Click AI Button
    # Button has text "🐯 AI"
    # Wait for editor to load (TextEditor component)
    expect(page.get_by_placeholder("一言コメントを入力してください...")).to_be_visible()

    # Click button
    page.get_by_title("🐯 Kotaro AI で22文字コメント生成").click()

    # 7. Assert Toast Message
    # Toast message should contain "表情: 余韻 (Soft)"
    # Toast is usually a div with text.
    expect(page.get_by_text("表情: 余韻 (Soft)")).to_be_visible()

    # 8. Screenshot
    page.screenshot(path="/home/jules/verification/kotaro_toast.png")

if __name__ == "__main__":
    os.makedirs("/home/jules/verification", exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            test_kotaro_toast(page)
            print("Verification script finished successfully.")
        except Exception as e:
            print(f"Verification script failed: {e}")
            page.screenshot(path="/home/jules/verification/failure.png")
        finally:
            browser.close()
