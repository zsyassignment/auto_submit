import os

from playwright.sync_api import sync_playwright

try:
    from playwright_stealth import Stealth
except ImportError:
    Stealth = None

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AUTH_FILE = os.path.join(BASE_DIR, "auth.json")

def save_login_state():
    playwright_cm = Stealth().use_sync(sync_playwright()) if Stealth else sync_playwright()
    with playwright_cm as p:
        browser = p.chromium.launch(
            headless=False,
            args=['--disable-blink-features=AutomationControlled'] 
        )
        context = browser.new_context()
        page = context.new_page()

        login_url = "https://developer.huaweicloud.com/codecraft2026" 
        page.goto(login_url)

        if Stealth is None:
            print("⚠️ 未安装 playwright-stealth，将以普通 Playwright 模式启动浏览器。")
        
        print("\n请手动完成登录操作，完成后按 Enter 键继续...")
        input()
        
        context.storage_state(path=AUTH_FILE)
        print(f"✅ 登录状态已保存至 {AUTH_FILE}")
        
        browser.close()

if __name__ == "__main__":
    save_login_state()
