from seleniumwire import webdriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from fake_useragent import UserAgent
import time
import random
import csv
import string
import os
import requests

# ---------------- CONFIG ----------------
AUTO_GENERATE_USERINFO = True
AUTO_GENERATE_NUMBER = 5
WAIT = 10  # increased to 10s for reliability
FIVESIM_API_KEY = os.getenv("FIVESIM_API_KEY")
FIVESIM_COUNTRY = "usa"
FIVESIM_OPERATOR = "any"
FIVESIM_PRODUCT = "google"

# ---------------- SELECTORS ----------------
SELECTORS = {
    "first_name": ["//input[@name='firstName']", "//*[@id='firstName']"],
    "last_name": ["//input[@name='lastName']", "//*[@id='lastName']"],
    "username": ["//input[@name='Username']", "//*[@id='username']", "//input[@id='username']"],
    "password": ["//input[@name='Passwd']", "//*[@id='Passwd']"],
    "confirm_password": ["//input[@name='PasswdAgain']", "//*[@id='ConfirmPasswd']"],
    "next": [
        "//button/span[text()='Next']",
        "//button[contains(text(),'Next')]",
        "//span[text()='Next']",
        "//span[text()='I agree']"
    ],
    "phone_number": ["//input[@id='phoneNumberId']", "//input[@name='phoneNumber']"],
    "code": ["//input[@name='code']"],
    "acc_day": ["//input[@id='day']", "//input[@name='day']"],
    "acc_month": ["//select[@id='month']", "//select[@name='month']"],
    "acc_year": ["//input[@id='year']", "//input[@name='year']"],
    "acc_gender": ["//select[@id='gender']", "//select[@name='gender']"],
    "username_warning": ["//*[@class='jibhHc']", "//*[contains(text(),'That username is taken')]"]
}

# ---------------- HELPERS ----------------
def generatePassword():
    chars = string.ascii_letters + string.digits + "!@#$%^&*"
    size = random.randint(10, 14)
    return ''.join(random.choice(chars) for _ in range(size))

def safe_type(driver, selectors, text):
    """Try multiple selectors until one works, then type text"""
    for selector in selectors:
        try:
            el = WebDriverWait(driver, WAIT).until(
                EC.presence_of_element_located((By.XPATH, selector))
            )
            el.clear()
            el.send_keys(text)
            print(f"✅ Typed into {selector}")
            return True
        except Exception:
            continue
    print(f"❌ Could not type into any selector from: {selectors}")
    return False

def safe_click(driver, selectors):
    """Try multiple selectors until one works"""
    for selector in selectors:
        try:
            el = WebDriverWait(driver, WAIT).until(
                EC.element_to_be_clickable((By.XPATH, selector))
            )
            el.click()
            print(f"✅ Clicked {selector}")
            return True
        except Exception:
            continue
    print(f"❌ Could not click any of {selectors}")
    return False

def safe_select(driver, selectors, value):
    """Try to select dropdown value by given selectors"""
    for selector in selectors:
        try:
            el = WebDriverWait(driver, WAIT).until(
                EC.presence_of_element_located((By.XPATH, selector))
            )
            Select(el).select_by_value(str(value))
            print(f"✅ Selected {value} in {selector}")
            return True
        except Exception:
            continue
    print(f"❌ Could not select {value} in {selectors}")
    return False

# def safe_custom_dropdown(driver, dropdown_xpath, option_xpath_template, value):
#     """
#     Clicks a custom dropdown and selects the option by value.
#     dropdown_xpath: XPath for the dropdown trigger
#     option_xpath_template: XPath template for the option, use {value} for replacement
#     value: The value to select (as string)
#     """
#     try:
#         # Click the dropdown to open it
#         dropdown = WebDriverWait(driver, WAIT).until(
#             EC.element_to_be_clickable((By.XPATH, dropdown_xpath))
#         )
#         dropdown.click()
#         time.sleep(1)  # Wait for options to appear

#         # Build the option XPath
#         option_xpath = option_xpath_template.format(value=value)
#         option = WebDriverWait(driver, WAIT).until(
#             EC.element_to_be_clickable((By.XPATH, option_xpath))
#         )
#         option.click()
#         print(f"✅ Selected custom dropdown value {value}")
#         return True
#     except Exception as e:
#         print(f"❌ Could not select custom dropdown value {value}: {e}")
#         return False

def safe_custom_dropdown(driver, dropdown_xpath, option_xpath_template, value):
    try:
        # Click the dropdown to open it
        dropdown = WebDriverWait(driver, WAIT).until(
            EC.element_to_be_clickable((By.XPATH, dropdown_xpath))
        )
        dropdown.click()
        time.sleep(1.5)  # Wait for dropdown animation

        # Wait for the dropdown menu to be visible
        WebDriverWait(driver, WAIT).until(
            EC.visibility_of_element_located((By.XPATH, "//ul[@jsname='rymPhb']"))
        )

        # Build the option XPath
        option_xpath = option_xpath_template.format(value=value)
        option = WebDriverWait(driver, WAIT).until(
            EC.element_to_be_clickable((By.XPATH, option_xpath))
        )
        driver.execute_script("arguments[0].scrollIntoView(true);", option)
        option.click()
        print(f"✅ Selected custom dropdown value {value}")
        return True
    except Exception as e:
        print(f"❌ Could not select custom dropdown value {value}: {e}")
        return False
    
def setDriver():
    wire_options = {'exclude_hosts': ['google-analytics.com'], 'verify_ssl': True}
    options = ChromeOptions()
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--no-sandbox')
    # options.add_argument('--headless=new')
    options.add_argument("disable-popup-blocking")
    options.add_argument("disable-notifications")
    options.add_argument('--ignore-ssl-errors=yes')
    options.add_argument('--ignore-certificate-errors')

    user_agent = UserAgent(
        fallback="Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
    ).random
    options.add_argument(f"user-agent={user_agent}")
    print(f"Using User Agent: {user_agent}")

    driver = webdriver.Chrome(
        service=Service("/usr/bin/chromedriver"),
        options=options,
        seleniumwire_options=wire_options
    )
    return driver

def buy_5sim_number():
    url = f"https://5sim.net/v1/user/buy/activation/{FIVESIM_COUNTRY}/{FIVESIM_OPERATOR}/{FIVESIM_PRODUCT}"
    headers = {"Authorization": f"Bearer {FIVESIM_API_KEY}"}
    resp = requests.get(url, headers=headers)
    resp.raise_for_status()
    data = resp.json()
    return data["id"], data["phone"]

def poll_5sim_sms(order_id, timeout=120):
    url = f"https://5sim.net/v1/user/check/{order_id}"
    headers = {"Authorization": f"Bearer {FIVESIM_API_KEY}"}
    for _ in range(timeout // 5):
        resp = requests.get(url, headers=headers)
        resp.raise_for_status()
        data = resp.json()
        if data["sms"]:
            return data["sms"][0]["code"]
        time.sleep(5)
    raise Exception("SMS code not received in time")

# ---------------- MAIN ----------------
def main():
    driver = None
    try:
        # Load name database
        if AUTO_GENERATE_USERINFO:
            try:
                with open("./data/First_Name_DB.csv", 'r') as f:
                    first_names = [row[0] for row in csv.reader(f)]
                with open("./data/Last_Name_DB.csv", 'r') as f:
                    last_names = [row[0] for row in csv.reader(f)]
                user_number = AUTO_GENERATE_NUMBER
            except FileNotFoundError:
                print("❌ Missing First_Name_DB.csv or Last_Name_DB.csv")
                return
        else:
            print("❌ User.csv mode not implemented")
            return

        for i in range(1, user_number + 1):
            print(f"\n################ User: {i} ################")
            first_name = random.choice(first_names)
            last_name = random.choice(last_names)
            password = generatePassword()
            month = random.randint(1, 12)
            day = random.randint(1, 28)
            year = random.randint(1980, 2000)
            birthday = f"{month}/{day}/{year}"
            print(f"{first_name}\t{last_name}\t{password}\t{birthday}")

            try:
                driver = setDriver()
                driver.get("https://accounts.google.com/signup/v2/webcreateaccount")
                time.sleep(2)  # Give page time to load

                success = True

                # Step 1: Fill name
                if not safe_type(driver, SELECTORS['first_name'], first_name):
                    print("❌ Failed to type first name")
                    success = False
                if not safe_type(driver, SELECTORS['last_name'], last_name):
                    print("❌ Failed to type last name")
                    success = False
                if not safe_click(driver, SELECTORS['next']):
                    print("❌ Failed to click Next after name")
                    success = False
                time.sleep(2)

                # Step 2: Birthday & Gender
                if not safe_type(driver, SELECTORS['acc_day'], str(day)):
                    print("❌ Failed to type day")
                    success = False
                if not safe_custom_dropdown(driver, "//div[@id='month']", "//li[@data-value='{value}']", str(month)):
                    print("❌ Failed to select month")
                    success = False
                if not safe_type(driver, SELECTORS['acc_year'], str(year)):
                    print("❌ Failed to type year")
                    success = False  
                gender_value = str(random.choice(["1", "2", "3"]))
                if not safe_custom_dropdown(driver, "//div[@id='gender']", "//li[@data-value='{value}']", gender_value):
                    print("❌ Failed to select gender")
                    success = False
                if not safe_click(driver, SELECTORS['next']):
                    print("❌ Failed to click Next after birthday/gender")
                    success = False
                time.sleep(2)

                # Step 3: Username
                try:
                    # Find all username radio buttons
                    radios = driver.find_elements(By.XPATH, "//input[@name='usernameRadio']")
                    if radios:
                        # Randomly select one of the suggested usernames
                        chosen_radio = random.choice(radios)
                        driver.execute_script("arguments[0].scrollIntoView(true);", chosen_radio)
                        chosen_radio.click()
                        print("✅ Selected suggested username")
                    else:
                        # If no radios, try to type a custom username
                        if safe_click(driver, ["//input[@name='Username']"]):
                            username = f"{first_name.lower()}.{last_name.lower()}{random.randint(1000,9999)}"
                            if safe_type(driver, ["//input[@name='Username']"], username):
                                print(f"✅ Typed custom username: {username}")
                            else:
                                print("❌ Failed to type custom username")
                                success = False
                        else:
                            print("❌ No username radios or input found")
                            success = False
                except Exception as e:
                    print(f"❌ Error in username selection: {e}")
                    success = False

                if not safe_click(driver, SELECTORS['next']):
                    print("❌ Failed to click Next after username")
                    success = False
                time.sleep(2)

                # Step 4: Password
                if not safe_type(driver, SELECTORS['password'], password):
                    print("❌ Failed to type password")
                    success = False
                if not safe_type(driver, SELECTORS['confirm_password'], password):
                    print("❌ Failed to type confirm password")
                    success = False
                if not safe_click(driver, SELECTORS['next']):
                    print("❌ Failed to click Next after password")
                    success = False
                time.sleep(2)

                # Step 5: Phone Verification with 5sim
                if any(driver.find_elements(By.XPATH, s) for s in SELECTORS['phone_number']):
                    print("⚠️ Buying phone number from 5sim...")
                    try:
                        order_id, phone = buy_5sim_number()
                        print(f"✅ Got phone: {phone}")
                        if not safe_type(driver, SELECTORS['phone_number'], phone):
                            print("❌ Failed to type phone number")
                            success = False
                        if not safe_click(driver, SELECTORS['next']):
                            print("❌ Failed to click Next after phone number")
                            success = False

                        print("⚠️ Waiting for SMS code...")
                        code = poll_5sim_sms(order_id)
                        print(f"✅ Got SMS code: {code}")
                        if not safe_type(driver, SELECTORS['code'], code):
                            print("❌ Failed to type SMS code")
                            success = False
                        if not safe_click(driver, SELECTORS['next']):
                            print("❌ Failed to click Next after SMS code")
                            success = False
                    except Exception as e:
                        print(f"❌ 5sim error: {e}")
                        if driver:
                            driver.save_screenshot(f"error_user_{i}_5sim.png")
                        driver.quit()
                        continue

                # Save account only if all steps succeeded
                if success:
                    with open("Created.txt", "a") as f:
                        f.write(f"{username}\t{password}\t{birthday}\n")
                    print(f"✅ Account created: {username}")
                else:
                    print(f"❌ Account creation failed for {username}")

            except Exception as e:
                print(f"❌ Error: {e}")
                if driver:
                    driver.save_screenshot(f"error_user_{i}.png")
            finally:
                if driver:
                    driver.quit()
                    driver = None

    finally:
        if driver:
            driver.quit()

if __name__ == "__main__":
    main()







# from seleniumwire import webdriver
# from selenium.webdriver.support import expected_conditions as EC
# from selenium.webdriver.chrome.service import Service
# from selenium.webdriver.chrome.options import Options as ChromeOptions
# from selenium.webdriver.support.ui import WebDriverWait, Select
# from selenium.webdriver.common.by import By
# from selenium.common.exceptions import TimeoutException, NoSuchElementException
# from webdriver_manager.chrome import ChromeDriverManager
# from fake_useragent import UserAgent
# import time
# import random
# import csv
# import string
# import os

# # ---------------- CONFIG ----------------
# AUTO_GENERATE_USERINFO = True
# AUTO_GENERATE_NUMBER = 5
# WAIT = 5

# # SMS API placeholder
# API_KEY = "c1220f82f1bfe3A2e5212c7908962b4d"
# COUNTRY_CODE = "175"  # Australia

# # ---------------- SELECTORS ----------------
# SELECTORS = {
#     "first_name": "//input[@name='firstName']",
#     "last_name": "//input[@name='lastName']",
#     "username": "//input[@name='Username']",
#     "password": "//input[@name='Passwd']",
#     "confirm_password": "//input[@name='PasswdAgain']",
#     "next": [
#         "//button/span[text()='Next']",
#         "//button[contains(text(),'Next')]",
#         "//span[text()='I agree']"
#     ],
#     "phone_number": "//input[@id='phoneNumberId']",
#     "code": "//input[@name='code']",
#     "acc_day": "//input[@id='day']",
#     "acc_month": "//select[@id='month']",
#     "acc_year": "//input[@id='year']",
#     "acc_gender": "//select[@id='gender']",
#     "username_warning": "//*[@class='jibhHc']"
# }

# # ---------------- HELPERS ----------------
# def generatePassword():
#     chars = string.ascii_letters + string.digits + "!@#$%^&*"
#     size = random.randint(8, 12)
#     return ''.join(random.choice(chars) for _ in range(size))

# def safe_click(driver, selectors):
#     """Try multiple selectors until one works"""
#     for selector in selectors:
#         try:
#             el = WebDriverWait(driver, WAIT).until(
#                 EC.element_to_be_clickable((By.XPATH, selector))
#             )
#             el.click()
#             return True
#         except:
#             continue
#     return False

# def setDriver():
#     wire_options = {
#         'exclude_hosts': ['google-analytics.com'],
#         'verify_ssl': True,
#     }

#     options = ChromeOptions()
#     options.add_argument('--disable-dev-shm-usage')
#     options.add_argument('--no-sandbox')
#     options.add_argument('--headless=new')
#     options.add_argument("disable-popup-blocking")
#     options.add_argument("disable-notifications")
#     options.add_argument('--ignore-ssl-errors=yes')
#     options.add_argument('--ignore-certificate-errors')

#     user_agent = UserAgent(
#         fallback="Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
#                  "AppleWebKit/537.36 (KHTML, like Gecko) "
#                  "Chrome/120.0.0.0 Safari/537.36"
#     ).random
#     options.add_argument(f"user-agent={user_agent}")
#     print(f"Using User Agent: {user_agent}")

#     driver = webdriver.Chrome(
#         service=Service(ChromeDriverManager().install()),
#         options=options,
#         seleniumwire_options=wire_options
#     )
#     return driver

# # ---------------- MAIN ----------------
# def main():
#     driver = None
#     try:
#         # Load name database
#         if AUTO_GENERATE_USERINFO:
#             try:
#                 with open("./data/First_Name_DB.csv", 'r') as f:
#                     first_names = [row[0] for row in csv.reader(f)]
#                 with open("./data/Last_Name_DB.csv", 'r') as f:
#                     last_names = [row[0] for row in csv.reader(f)]
#                 user_number = AUTO_GENERATE_NUMBER
#             except FileNotFoundError:
#                 print("Missing First_Name_DB.csv or Last_Name_DB.csv")
#                 return
#         else:
#             print("User.csv mode not implemented")
#             return

#         # Loop accounts
#         for i in range(1, user_number + 1):
#             print(f"\n################ User: {i} ################")
#             first_name = random.choice(first_names)
#             last_name = random.choice(last_names)
#             password = generatePassword()
#             month = random.randint(1, 12)
#             day = random.randint(1, 28)
#             year = random.randint(1980, 2000)
#             birthday = f"{month}/{day}/{year}"
#             print(f"{first_name}\t{last_name}\t{password}\t{birthday}")

#             try:
#                 driver = setDriver()
#                 driver.get("https://accounts.google.com/signup/v2/webcreateaccount?flowName=GlifWebSignIn&flowEntry=SignUp")
#                 time.sleep(WAIT)

#                 # Step 1: Fill name
#                 WebDriverWait(driver, WAIT).until(
#                     EC.presence_of_element_located((By.XPATH, SELECTORS['first_name']))
#                 ).send_keys(first_name)
#                 driver.find_element(By.XPATH, SELECTORS['last_name']).send_keys(last_name)
#                 safe_click(driver, SELECTORS['next'])

#                 # Step 2: Birthday & Gender
#                 time.sleep(WAIT)
#                 try:
#                     driver.find_element(By.XPATH, SELECTORS['acc_day']).send_keys(str(day))
#                 except:
#                     print("Day input not found!")

#                 try:
#                     Select(driver.find_element(By.XPATH, SELECTORS['acc_month'])).select_by_value(str(month))
#                 except:
#                     print("Month dropdown not found!")

#                 try:
#                     driver.find_element(By.XPATH, SELECTORS['acc_year']).send_keys(str(year))
#                 except:
#                     print("Year input not found!")

#                 try:
#                     Select(driver.find_element(By.XPATH, SELECTORS['acc_gender'])).select_by_value("1")
#                 except:
#                     print("Gender select not found!")

#                 safe_click(driver, SELECTORS['next'])

#                 # Step 3: Username
#                 time.sleep(WAIT)
#                 username = f"{first_name.lower()}.{last_name.lower()}{random.randint(1000,9999)}"
#                 WebDriverWait(driver, WAIT).until(
#                     EC.presence_of_element_located((By.XPATH, SELECTORS['username']))
#                 ).send_keys(username)
#                 safe_click(driver, SELECTORS['next'])

#                 if driver.find_elements(By.XPATH, SELECTORS['username_warning']):
#                     print("Username taken, skipping user")
#                     driver.quit()
#                     continue

#                 # Step 4: Password
#                 WebDriverWait(driver, WAIT).until(
#                     EC.presence_of_element_located((By.XPATH, SELECTORS['password']))
#                 ).send_keys(password)
#                 driver.find_element(By.XPATH, SELECTORS['confirm_password']).send_keys(password)
#                 safe_click(driver, SELECTORS['next'])

#                 # Step 5: Phone Verification
#                 if driver.find_elements(By.XPATH, SELECTORS['phone_number']):
#                     print("Phone number required (SMS integration not implemented)")

#                 # Save account
#                 with open("Created.txt", "a") as f:
#                     f.write(f"{username}\t{password}\t{birthday}\n")

#                 print(f"✅ Account created: {username}")

#             except Exception as e:
#                 print(f"Error: {e}")
#                 driver.save_screenshot(f"error_user_{i}.png")
#             finally:
#                 if driver:
#                     driver.quit()
#                     driver = None

#     finally:
#         if driver:
#             driver.quit()

# if __name__ == "__main__":
#     main()
