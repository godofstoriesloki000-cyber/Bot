import os, requests
from playwright.sync_api import sync_playwright

EMAIL = os.environ["MH_EMAIL"]
SIFRE = os.environ["MH_SIFRE"]
TG_TOKEN = os.environ.get("TG_TOKEN")
TG_CHAT = os.environ.get("TG_CHAT")
ADRES = "seniorcraft"
URL = "https://mc.marthost.net/"

def bildir(m):
    print(m)
    if TG_TOKEN:
        requests.post(f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage",
                      data={"chat_id": TG_CHAT, "text": m})

def arsivde_mi(page):
    return page.get_by_text("Arşivde").count() > 0

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.set_default_timeout(20000)
    try:
        page.goto(URL, wait_until="domcontentloaded")
        page.wait_for_timeout(4000)
        page.screenshot(path="1_acilis.png")

        if page.locator("input[type=password]").count() > 0:
            alan = page.locator("input:not([type=password]):not([type=hidden]):visible").first
            alan.fill(EMAIL)
            page.fill("input[type=password]", SIFRE)
            page.screenshot(path="2_giris_doldu.png")
            page.locator("input[type=password]").press("Enter")
            page.wait_for_timeout(6000)

        page.goto(URL, wait_until="domcontentloaded")
        page.wait_for_timeout(5000)
        page.screenshot(path="3_ana_sayfa.png")

        if not arsivde_mi(page):
            print("Sunucu zaten aktif ya da kart/giriş bulunamadı. 3_ana_sayfa.png'ye bak.")
        else:
            page.get_by_role("button", name="Geri Yükle").first.click()
            page.wait_for_timeout(1500)
            kutu = page.locator("input[type=text]:visible").first
            kutu.fill("")
            kutu.fill(ADRES)
            page.wait_for_timeout(2500)
            page.screenshot(path="4_modal.png")
            page.get_by_role("button", name="Geri Yükle").last.click()
            page.wait_for_timeout(7000)
            page.screenshot(path="5_sonuc.png")

            page.goto(URL, wait_until="domcontentloaded")
            page.wait_for_timeout(5000)
            if not arsivde_mi(page):
                bildir(f"✅ Sunucu geri yüklendi: {ADRES}.mctr.tr")
            else:
                print("Olmadı (kontenjan dolu olabilir), 5 dk sonra tekrar.")
    except Exception as e:
        print("Hata:", e)
        page.screenshot(path="hata.png")
    finally:
        browser.close()
