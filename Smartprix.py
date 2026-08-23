import time
import csv
import undetected_chromedriver as uc

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# -------------------- User Input --------------------
max_clicks = int(input("Enter number of 'Load More' clicks: "))

# -------------------- Start Chrome --------------------
driver = uc.Chrome(version_main=149)
driver.maximize_window()

try:
    driver.get("https://www.smartprix.com/mobiles")

    wait = WebDriverWait(driver, 20)

    # Wait until first products appear
    wait.until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div.sm-product"))
    )

    print("Website Loaded Successfully")

    click_count = 0

    # -------------------- Click Load More --------------------
    while click_count < max_clicks:
        try:
            old_count = len(driver.find_elements(By.CSS_SELECTOR, "div.sm-product"))

            # Scroll to bottom
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)

            # Locate Load More button
            load_more = wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH, "/html/body/div/main/div[1]/div[3]/div/div[3]")
                )
            )

            # Scroll button into view
            driver.execute_script(
                "arguments[0].scrollIntoView({block:'center'});",
                load_more
            )

            time.sleep(1)

            # Click button
            driver.execute_script("arguments[0].click();", load_more)

            click_count += 1
            print(f"Load More clicked: {click_count}")

            # Wait for new products
            wait.until(
                lambda d: len(d.find_elements(By.CSS_SELECTOR, "div.sm-product")) > old_count
            )

            time.sleep(2)

        except Exception as e:
            print("No more Load More button found.")
            break

    # -------------------- Scrape Products --------------------
    products = driver.find_elements(By.CSS_SELECTOR, "div.sm-product")

    print(f"Total Products Found: {len(products)}")

    data = []

    for product in products:

        # Product Name
        try:
            name = product.find_element(By.CSS_SELECTOR, "a.name h2").text
        except Exception:
            name = ""

        # Specifications
        try:
            specs = product.find_elements(By.CSS_SELECTOR, "ul.sm-feat.specs li")
            specifications = " | ".join(spec.text for spec in specs)
        except Exception:
            specifications = ""

        # Price
        try:
            price = product.find_element(By.CSS_SELECTOR, "span.price").text
        except Exception:
            price = ""

        # Image URL
        try:
            image = product.find_element(By.CSS_SELECTOR, "img.sm-img").get_attribute("src")
        except Exception:
            image = ""

        # Product Link
        try:
            link = product.find_element(By.CSS_SELECTOR, "a.name").get_attribute("href")
        except Exception:
            link = ""

        data.append([name, specifications, price, image, link])

    # -------------------- Save CSV --------------------
    with open("smartprix.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        writer.writerow([
            "Product Name",
            "Specifications",
            "Price",
            "Image URL",
            "Product Link"
        ])

        writer.writerows(data)

    print(f"\nSuccessfully Scraped {len(data)} Products")
    print("CSV file saved as smartprix.csv")

except Exception as e:
    print("Error:", e)

finally:
    driver.quit()