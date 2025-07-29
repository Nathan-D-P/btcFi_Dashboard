from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from database import insert_pool
import time

def fetch_babylon_apy():
    options = Options()
    options.add_argument("--headless")
    driver = webdriver.Chrome(options=options)

    try:
        driver.get("https://btcstaking.babylonlabs.io/")
        time.sleep(8)

        elements = driver.find_elements(By.XPATH, "//*[contains(text(), '%')]")
        for el in elements:
            text = el.text.strip()
            if "%" in text and len(text) < 10:
                apy = float(text.replace("%", "").strip())
                print(f"✅ Found Babylon BTC APY: {apy}%")
                return [{
                    "symbol": "BABY-BTC",
                    "project": "Babylon",
                    "apy": apy
                }]
        else:
            print("❌ APY not found on page.")
            return []

    except Exception as e:
        print(f"❌ Failed to fetch Babylon APY: {e}")
        return []

    finally:
        driver.quit()


if __name__ == "__main__":
    fetch_babylon_apy()
