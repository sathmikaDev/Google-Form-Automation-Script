import time
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
# from selenium.webdriver.chrome.options import Options


def random_email():
    return f"uvindu{random.randint(100, 999)}@gmail.com"


def fill_and_submit_form(url, driver_path=None):
    options = webdriver.ChromeOptions()
    # options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)

    try:
        driver.get(url)
        wait = WebDriverWait(driver, 10)

        page = 1
        while True:
            try:
                wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div[role='listitem']")))
                questions = driver.find_elements(By.CSS_SELECTOR, "div[role='listitem']")

                for question in questions:
                    try:
                        # Fill email or text input
                        text_input = question.find_element(By.CSS_SELECTOR, "input[type='email'], input[type='text']")
                        if text_input:
                            text_input.clear()
                            text_input.send_keys(random_email())
                    except NoSuchElementException:
                        pass

                    try:
                        question_text = question.text.strip().lower()
                        radio_buttons = question.find_elements(By.CSS_SELECTOR, "div[role='radio']")
                        if radio_buttons:
                            if "age group" in question_text:
                                # Rule 1: Always second option for Age Group
                                if len(radio_buttons) >= 2:
                                    driver.execute_script("arguments[0].click();", radio_buttons[1])
                            elif len(radio_buttons) == 5:
                                # Rule 2: Likert scale → only 4 or 5
                                driver.execute_script("arguments[0].click();", random.choice(radio_buttons[3:5]))
                            else:
                                # Rule 3: Other radios → random
                                driver.execute_script("arguments[0].click();", random.choice(radio_buttons))
                    except NoSuchElementException:
                        pass

                # ---- Locate Next/Submit properly ----
                next_button = None
                submit_button = None

                try:
                    next_button = driver.find_element(
                        By.XPATH,
                        "//div[@role='button'][.//span[normalize-space(text())='Next']]"
                    )
                except NoSuchElementException:
                    pass

                try:
                    submit_button = driver.find_element(
                        By.XPATH,
                        "//div[@role='button'][.//span[normalize-space(text())='Submit']]"
                    )
                except NoSuchElementException:
                    pass

                if next_button:
                    driver.execute_script("arguments[0].click();", next_button)
                    time.sleep(random.uniform(1, 3))
                    page += 1
                elif submit_button:
                    driver.execute_script("arguments[0].click();", submit_button)
                    time.sleep(2)
                    print(f"Form submitted (Pages: {page})")
                    break
                else:
                    print("⚠️ No Next/Submit found, dumping buttons for debugging...")
                    buttons = driver.find_elements(By.CSS_SELECTOR, "div[role='button']")
                    for b in buttons:
                        print("Button text:", b.text)
                    break

            except TimeoutException:
                print("Timeout waiting for page elements.")
                break
            except Exception as e:
                print(f"Error on page {page}: {str(e)}")
                break

    except Exception as e:
        print(f"Error during form filling: {str(e)}")
    finally:
        driver.quit()


if __name__ == "__main__":
    form_url = "https://docs.google.com/forms/d/e/1FAIpQLSfwcqBi9IR2TFlZToztLkzU_3psAjUYcFAykhoC9NvSv3A2rw/viewform?usp=header&hl=en"
    num_responses = 50

    print(f"Starting to fill {num_responses} form responses...")

    for i in range(num_responses):
        try:
            print(f"Response {i + 1}/{num_responses}")
            fill_and_submit_form(form_url)
            time.sleep(random.uniform(5, 15))
        except KeyboardInterrupt:
            print("\nScript interrupted by user. Stopping...")
            break
        except Exception as e:
            print(f"Error in response {i + 1}: {str(e)}")
            continue

    print("Completed.")
