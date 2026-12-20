import os, requests
from playwright.sync_api import sync_playwright

EMAIL = os.environ["MH_EMAIL"]
SIFRE = os.environ["MH_SIFRE"]
TG_TOKEN = os.environ.get("TG_TOKEN")
TG_CHAT = os.environ.get("TG_CHAT")
ADRES = "seniorcraft"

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
    try:
        page.goto("https://mc.marthost.net/")
        page.wait_for_load_state("networkidle")
        page.fill("input[type=email], input[name=email], input[name=username], input[type=text]", EMAIL)
        page.fill("input[type=password]", SIFRE)
        page.click("button[type=submit]")
        page.wait_for_load_state("networkidle")

        page.goto("https://mc.marthost.net/")
        page.wait_for_load_state("networkidle")

        if not arsivde_mi(page):
            print("Sunucu zaten aktif ya da kart bulunamadı.")
        else:
            page.get_by_role("button", name="Geri Yükle").first.click()
            page.wait_for_timeout(1000)
            kutu = page.locator("input[type=text]:visible").first
            kutu.fill("")
            kutu.fill(ADRES)
            page.wait_for_timeout(2000)
            page.get_by_role("button", name="Geri Yükle").last.click()
            page.wait_for_timeout(6000)
            page.screenshot(path="son_deneme.png")

            page.goto("https://mc.marthost.net/")
            page.wait_for_load_state("networkidle")
            if not arsivde_mi(page):
                bildir(f"✅ Sunucu geri yüklendi: {ADRES}.mctr.tr")
            else:
                print("Olmadı (kontenjan dolu olabilir), 5 dk sonra tekrar.")
    except Exception as e:
        print("Hata:", e)
        page.screenshot(path="hata.png")
    finally:
        browser.close()
