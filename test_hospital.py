"""
MediCare Hospital Management System - Selenium Test Suite
=========================================================

This file contains comprehensive Selenium tests for all 5 pages.

HOW TO RUN:
    1. Start the Flask server:  python app.py
    2. In another terminal, run: python test_hospital.py
    3. Or run with pytest:        pytest test_hospital.py -v

REQUIREMENTS:
    pip install selenium pytest webdriver-manager

BASE URL:
    http://127.0.0.1:5000
"""

import time
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# ============================================================
# CONFIGURATION
# ============================================================
BASE_URL = "http://127.0.0.1:5000"
VALID_USERNAME = "admin"
VALID_PASSWORD = "admin123"
INVALID_USERNAME = "wronguser"
INVALID_PASSWORD = "wrongpass"
IMPLICIT_WAIT = 10


# ============================================================
# FIXTURES (Setup & Teardown)
# ============================================================
@pytest.fixture
def driver():
    """
    Creates a Chrome WebDriver instance.
    Runs before each test. Quits after each test.
    """
    options = Options()
    # Uncomment below to run headless (no browser window)
    # options.add_argument("--headless")
    options.add_argument("--window-size=1920,1080")

    drv = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    drv.implicitly_wait(IMPLICIT_WAIT)
    yield drv
    drv.quit()


@pytest.fixture
def logged_in_driver(driver):
    """
    Logs in before the test and returns the driver.
    Useful for tests that require authentication.
    """
    driver.get(BASE_URL)
    driver.find_element(By.ID, "username").send_keys(VALID_USERNAME)
    driver.find_element(By.ID, "password").send_keys(VALID_PASSWORD)
    driver.find_element(By.ID, "loginBtn").click()

    # Wait until dashboard loads
    WebDriverWait(driver, IMPLICIT_WAIT).until(
        EC.presence_of_element_located((By.ID, "logoutBtn"))
    )
    return driver


# ============================================================
# TEST 1: LOGIN PAGE
# ============================================================
class TestLoginPage:

    def test_page_loads(self, driver):
        """Verify the login page loads correctly."""
        driver.get(BASE_URL)
        assert "Login" in driver.title or "MediCare" in driver.title
        assert driver.find_element(By.ID, "username").is_displayed()
        assert driver.find_element(By.ID, "password").is_displayed()
        assert driver.find_element(By.ID, "loginBtn").is_displayed()
        print("✅ Login page loads correctly")

    def test_valid_login(self, driver):
        """Test login with correct credentials."""
        driver.get(BASE_URL)
        driver.find_element(By.ID, "username").send_keys(VALID_USERNAME)
        driver.find_element(By.ID, "password").send_keys(VALID_PASSWORD)
        driver.find_element(By.ID, "loginBtn").click()

        # Should redirect to dashboard
        WebDriverWait(driver, IMPLICIT_WAIT).until(
            EC.url_contains("dashboard")
        )
        assert "Dashboard" in driver.title
        print("✅ Valid login works")

    def test_invalid_login_shows_error(self, driver):
        """Test login with wrong credentials shows error message."""
        driver.get(BASE_URL)
        driver.find_element(By.ID, "username").send_keys(INVALID_USERNAME)
        driver.find_element(By.ID, "password").send_keys(INVALID_PASSWORD)
        driver.find_element(By.ID, "loginBtn").click()

        # Error message should appear
        error_msg = WebDriverWait(driver, IMPLICIT_WAIT).until(
            EC.visibility_of_element_located((By.ID, "errorMsg"))
        )
        assert error_msg.is_displayed()
        assert "Invalid" in error_msg.text
        print("✅ Invalid login shows error")

    def test_empty_fields_login(self, driver):
        """Test that empty fields don't crash the app."""
        driver.get(BASE_URL)
        driver.find_element(By.ID, "loginBtn").click()

        # Should still be on login page (no redirect)
        assert "Login" in driver.title or driver.find_element(By.ID, "loginForm").is_displayed()
        print("✅ Empty fields handled gracefully")


# ============================================================
# TEST 2: DASHBOARD PAGE
# ============================================================
class TestDashboardPage:

    def test_dashboard_stats_load(self, logged_in_driver):
        """Verify dashboard stats are visible."""
        driver = logged_in_driver

        assert driver.find_element(By.ID, "totalPatients").is_displayed()
        assert driver.find_element(By.ID, "todayAppts").is_displayed()
        assert driver.find_element(By.ID, "logoutBtn").is_displayed()
        print("✅ Dashboard stats load")

    def test_navigation_to_patients(self, logged_in_driver):
        """Test sidebar navigation to Patients page."""
        driver = logged_in_driver

        driver.find_element(By.LINK_TEXT, "👥 Patients").click()
        WebDriverWait(driver, IMPLICIT_WAIT).until(
            EC.presence_of_element_located((By.ID, "addPatientBtn"))
        )
        assert "Patients" in driver.title
        print("✅ Navigation to Patients works")

    def test_navigation_to_appointments(self, logged_in_driver):
        """Test sidebar navigation to Appointments page."""
        driver = logged_in_driver

        driver.find_element(By.LINK_TEXT, "📅 Appointments").click()
        WebDriverWait(driver, IMPLICIT_WAIT).until(
            EC.presence_of_element_located((By.ID, "apptForm"))
        )
        assert "Appointments" in driver.title
        print("✅ Navigation to Appointments works")

    def test_navigation_to_settings(self, logged_in_driver):
        """Test sidebar navigation to Settings page."""
        driver = logged_in_driver

        driver.find_element(By.LINK_TEXT, "⚙️ Settings").click()
        WebDriverWait(driver, IMPLICIT_WAIT).until(
            EC.presence_of_element_located((By.ID, "profileForm"))
        )
        assert "Settings" in driver.title
        print("✅ Navigation to Settings works")

    def test_logout_redirects_to_login(self, logged_in_driver):
        """Test logout button redirects back to login."""
        driver = logged_in_driver

        driver.find_element(By.ID, "logoutBtn").click()
        WebDriverWait(driver, IMPLICIT_WAIT).until(
            EC.presence_of_element_located((By.ID, "loginForm"))
        )
        assert driver.find_element(By.ID, "username").is_displayed()
        print("✅ Logout redirects to login")


# ============================================================
# TEST 3: PATIENTS PAGE
# ============================================================
class TestPatientsPage:

    def test_patient_table_loads(self, logged_in_driver):
        """Verify patient table has data."""
        driver = logged_in_driver
        driver.get(f"{BASE_URL}/patients.html")

        table = WebDriverWait(driver, IMPLICIT_WAIT).until(
            EC.presence_of_element_located((By.ID, "patientsTable"))
        )
        rows = table.find_elements(By.TAG_NAME, "tr")
        assert len(rows) > 0
        print(f"✅ Patient table loads with {len(rows)} rows")

    def test_search_patient(self, logged_in_driver):
        """Test search functionality filters patients."""
        driver = logged_in_driver
        driver.get(f"{BASE_URL}/patients.html")

        search_box = driver.find_element(By.ID, "searchInput")
        search_box.clear()
        search_box.send_keys("John")

        time.sleep(1)  # Allow filter to apply

        table = driver.find_element(By.ID, "patientsTable")
        assert "John" in table.text
        print("✅ Search filters patients correctly")

    def test_add_patient_modal(self, logged_in_driver):
        """Test opening and closing the Add Patient modal."""
        driver = logged_in_driver
        driver.get(f"{BASE_URL}/patients.html")

        driver.find_element(By.ID, "addPatientBtn").click()
        modal = WebDriverWait(driver, IMPLICIT_WAIT).until(
            EC.visibility_of_element_located((By.ID, "patientModal"))
        )
        assert modal.is_displayed()

        # Close modal
        driver.find_element(By.XPATH, "//button[contains(text(),'Cancel')]").click()
        time.sleep(0.5)
        assert "active" not in modal.get_attribute("class")
        print("✅ Add patient modal opens and closes")

    def test_add_new_patient(self, logged_in_driver):
        """Test adding a new patient through the modal."""
        driver = logged_in_driver
        driver.get(f"{BASE_URL}/patients.html")

        driver.find_element(By.ID, "addPatientBtn").click()
        WebDriverWait(driver, IMPLICIT_WAIT).until(
            EC.visibility_of_element_located((By.ID, "patientModal"))
        )

        # Fill the form
        driver.find_element(By.ID, "pName").send_keys("Test Patient Selenium")
        driver.find_element(By.ID, "pAge").send_keys("28")
        Select(driver.find_element(By.ID, "pGender")).select_by_visible_text("Female")
        driver.find_element(By.ID, "pCondition").send_keys("Testing Condition")
        Select(driver.find_element(By.ID, "pStatus")).select_by_visible_text("Admitted")

        # Submit
        driver.find_element(By.XPATH, "//button[@type='submit']").click()

        time.sleep(1)

        # Verify patient appears in table
        table = driver.find_element(By.ID, "patientsTable")
        assert "Test Patient Selenium" in table.text
        print("✅ New patient added successfully")

    def test_edit_patient(self, logged_in_driver):
        """Test editing an existing patient."""
        driver = logged_in_driver
        driver.get(f"{BASE_URL}/patients.html")

        # Click first Edit button
        edit_buttons = driver.find_elements(By.XPATH, "//button[contains(text(),'Edit')]")
        if len(edit_buttons) > 0:
            edit_buttons[0].click()

            WebDriverWait(driver, IMPLICIT_WAIT).until(
                EC.visibility_of_element_located((By.ID, "patientModal"))
            )

            # Modify name
            name_field = driver.find_element(By.ID, "pName")
            name_field.clear()
            name_field.send_keys("Updated Name")

            driver.find_element(By.XPATH, "//button[@type='submit']").click()
            time.sleep(1)

            table = driver.find_element(By.ID, "patientsTable")
            assert "Updated Name" in table.text
            print("✅ Patient edited successfully")
        else:
            print("⚠️ No patients to edit, skipping")

    def test_delete_patient(self, logged_in_driver):
        """Test deleting a patient."""
        driver = logged_in_driver
        driver.get(f"{BASE_URL}/patients.html")

        # Find a patient to delete (the one we just added)
        rows = driver.find_elements(By.XPATH, "//tbody/tr")
        initial_count = len(rows)

        if initial_count > 0:
            # Click last Delete button (our newly added patient)
            delete_buttons = driver.find_elements(By.XPATH, "//button[contains(text(),'Delete')]")
            delete_buttons[-1].click()

            # Handle confirmation alert
            alert = WebDriverWait(driver, IMPLICIT_WAIT).until(EC.alert_is_present())
            alert.accept()

            time.sleep(1)

            new_rows = driver.find_elements(By.XPATH, "//tbody/tr")
            assert len(new_rows) < initial_count
            print("✅ Patient deleted successfully")
        else:
            print("⚠️ No patients to delete, skipping")


# ============================================================
# TEST 4: APPOINTMENTS PAGE
# ============================================================
class TestAppointmentsPage:

    def test_appointment_form_loads(self, logged_in_driver):
        """Verify appointment scheduling form is present."""
        driver = logged_in_driver
        driver.get(f"{BASE_URL}/appointments.html")

        assert driver.find_element(By.ID, "apptForm").is_displayed()
        assert driver.find_element(By.ID, "apptPatient").is_displayed()
        assert driver.find_element(By.ID, "apptDoctor").is_displayed()
        assert driver.find_element(By.ID, "apptDate").is_displayed()
        assert driver.find_element(By.ID, "apptTime").is_displayed()
        print("✅ Appointment form loads")

    def test_schedule_appointment(self, logged_in_driver):
        """Test scheduling a new appointment."""
        driver = logged_in_driver
        driver.get(f"{BASE_URL}/appointments.html")

        driver.find_element(By.ID, "apptPatient").send_keys("Selenium Test Patient")
        Select(driver.find_element(By.ID, "apptDoctor")).select_by_visible_text("Dr. Chen - Neurology")
        driver.find_element(By.ID, "apptDate").send_keys("12-25-2026")
        driver.find_element(By.ID, "apptTime").send_keys("10:30")
        driver.find_element(By.ID, "apptNotes").send_keys("Automated test appointment")

        driver.find_element(By.CSS_SELECTOR, "#apptForm button").click()

        time.sleep(1)

        appointments_list = driver.find_element(By.ID, "appointmentsList")
        assert "Selenium Test Patient" in appointments_list.text
        print("✅ Appointment scheduled successfully")

    def test_filter_appointments_by_status(self, logged_in_driver):
        """Test filtering appointments by status dropdown."""
        driver = logged_in_driver
        driver.get(f"{BASE_URL}/appointments.html")

        status_filter = Select(driver.find_element(By.ID, "filterStatus"))
        status_filter.select_by_visible_text("Scheduled")
        time.sleep(1)

        appointments_list = driver.find_element(By.ID, "appointmentsList")
        # Should show appointments or empty state
        assert appointments_list.is_displayed()
        print("✅ Appointment filter works")

    def test_cancel_appointment(self, logged_in_driver):
        """Test cancelling a scheduled appointment."""
        driver = logged_in_driver
        driver.get(f"{BASE_URL}/appointments.html")

        # Find cancel buttons
        cancel_buttons = driver.find_elements(By.XPATH, "//button[contains(text(),'Cancel')]")
        if len(cancel_buttons) > 0:
            cancel_buttons[0].click()
            time.sleep(1)

            # Verify status changed to Cancelled
            appointments_list = driver.find_element(By.ID, "appointmentsList")
            assert "Cancelled" in appointments_list.text
            print("✅ Appointment cancelled successfully")
        else:
            print("⚠️ No scheduled appointments to cancel, skipping")


# ============================================================
# TEST 5: SETTINGS PAGE
# ============================================================
class TestSettingsPage:

    def test_settings_form_loads(self, logged_in_driver):
        """Verify settings page loads with all elements."""
        driver = logged_in_driver
        driver.get(f"{BASE_URL}/settings.html")

        assert driver.find_element(By.ID, "profileForm").is_displayed()
        assert driver.find_element(By.ID, "displayName").is_displayed()
        assert driver.find_element(By.ID, "email").is_displayed()
        assert driver.find_element(By.ID, "department").is_displayed()
        assert driver.find_element(By.ID, "saveProfile").is_displayed()
        print("✅ Settings form loads")

    def test_update_profile(self, logged_in_driver):
        """Test updating profile information."""
        driver = logged_in_driver
        driver.get(f"{BASE_URL}/settings.html")

        name_field = driver.find_element(By.ID, "displayName")
        name_field.clear()
        name_field.send_keys("Selenium Tester")

        email_field = driver.find_element(By.ID, "email")
        email_field.clear()
        email_field.send_keys("selenium@test.com")

        Select(driver.find_element(By.ID, "department")).select_by_visible_text("Cardiology")

        driver.find_element(By.ID, "saveProfile").click()

        # Wait for toast notification
        toast = WebDriverWait(driver, IMPLICIT_WAIT).until(
            EC.visibility_of_element_located((By.ID, "toast"))
        )
        assert toast.is_displayed()
        assert "successfully" in toast.text.lower()
        print("✅ Profile updated and toast shown")

    def test_toggle_switches(self, logged_in_driver):
        """Test clicking toggle switches."""
        driver = logged_in_driver
        driver.get(f"{BASE_URL}/settings.html")

        # Get initial state of SMS toggle
        sms_toggle = driver.find_element(By.ID, "smsAlerts")
        initial_state = sms_toggle.is_selected()

        # Click the toggle (via the label/slider)
        driver.find_element(By.XPATH, "//label[@for='smsAlerts']").click()

        time.sleep(0.5)

        # State should have changed
        new_state = driver.find_element(By.ID, "smsAlerts").is_selected()
        assert new_state != initial_state
        print("✅ Toggle switch works")


# ============================================================
# TEST 6: SECURITY / SESSION
# ============================================================
class TestSecurity:

    def test_unauthorized_access_redirects(self, driver):
        """Test that accessing dashboard without login redirects to login."""
        # Clear localStorage by navigating and executing JS
        driver.get(BASE_URL)
        driver.execute_script("localStorage.clear();")

        # Try to access dashboard directly
        driver.get(f"{BASE_URL}/dashboard.html")

        time.sleep(1)

        # Should be redirected back to login
        assert driver.find_element(By.ID, "loginForm").is_displayed()
        print("✅ Unauthorized access redirects to login")


# ============================================================
# RUN AS STANDALONE SCRIPT (without pytest)
# ============================================================
if __name__ == "__main__":
    print("=" * 60)
    print("🏥 MediCare Selenium Test Suite - Standalone Mode")
    print("=" * 60)
    print("Make sure Flask server is running: python app.py")
    print("=" * 60)

    # Create a single driver for all tests
    options = Options()
    options.add_argument("--window-size=1920,1080")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    driver.implicitly_wait(IMPLICIT_WAIT)

    try:
        # --- LOGIN TESTS ---
        print("\n📋 TESTING: LOGIN PAGE")
        print("-" * 40)

        driver.get(BASE_URL)
        assert "MediCare" in driver.title or "Login" in driver.title
        print("✅ Page loads")

        driver.find_element(By.ID, "username").send_keys(VALID_USERNAME)
        driver.find_element(By.ID, "password").send_keys(VALID_PASSWORD)
        driver.find_element(By.ID, "loginBtn").click()
        WebDriverWait(driver, IMPLICIT_WAIT).until(EC.url_contains("dashboard"))
        print("✅ Valid login works")

        # --- DASHBOARD TESTS ---
        print("\n📋 TESTING: DASHBOARD")
        print("-" * 40)

        assert driver.find_element(By.ID, "totalPatients").is_displayed()
        print("✅ Stats load")

        driver.find_element(By.LINK_TEXT, "👥 Patients").click()
        WebDriverWait(driver, IMPLICIT_WAIT).until(EC.presence_of_element_located((By.ID, "addPatientBtn")))
        print("✅ Navigation works")

        # --- PATIENTS TESTS ---
        print("\n📋 TESTING: PATIENTS")
        print("-" * 40)

        driver.find_element(By.ID, "searchInput").send_keys("John")
        time.sleep(1)
        assert "John" in driver.find_element(By.ID, "patientsTable").text
        print("✅ Search works")

        driver.find_element(By.ID, "addPatientBtn").click()
        WebDriverWait(driver, IMPLICIT_WAIT).until(EC.visibility_of_element_located((By.ID, "patientModal")))
        print("✅ Modal opens")

        driver.find_element(By.ID, "pName").send_keys("AutoTest Patient")
        driver.find_element(By.ID, "pAge").send_keys("35")
        Select(driver.find_element(By.ID, "pGender")).select_by_visible_text("Male")
        driver.find_element(By.ID, "pCondition").send_keys("Auto Condition")
        Select(driver.find_element(By.ID, "pStatus")).select_by_visible_text("Admitted")
        driver.find_element(By.XPATH, "//button[@type='submit']").click()
        time.sleep(1)
        assert "AutoTest Patient" in driver.find_element(By.ID, "patientsTable").text
        print("✅ Patient added")

        # --- APPOINTMENTS TESTS ---
        print("\n📋 TESTING: APPOINTMENTS")
        print("-" * 40)

        driver.find_element(By.LINK_TEXT, "📅 Appointments").click()
        WebDriverWait(driver, IMPLICIT_WAIT).until(EC.presence_of_element_located((By.ID, "apptForm")))

        driver.find_element(By.ID, "apptPatient").send_keys("Auto Appt Patient")
        Select(driver.find_element(By.ID, "apptDoctor")).select_by_visible_text("Dr. Patel - Orthopedics")
        driver.find_element(By.ID, "apptDate").send_keys("12-25-2026")
        driver.find_element(By.ID, "apptTime").send_keys("14:00")
        driver.find_element(By.CSS_SELECTOR, "#apptForm button").click()
        time.sleep(1)
        assert "Auto Appt Patient" in driver.find_element(By.ID, "appointmentsList").text
        print("✅ Appointment scheduled")

        # --- SETTINGS TESTS ---
        print("\n📋 TESTING: SETTINGS")
        print("-" * 40)

        driver.find_element(By.LINK_TEXT, "⚙️ Settings").click()
        WebDriverWait(driver, IMPLICIT_WAIT).until(EC.presence_of_element_located((By.ID, "profileForm")))

        name_field = driver.find_element(By.ID, "displayName")
        name_field.clear()
        name_field.send_keys("Auto Tester")
        driver.find_element(By.ID, "saveProfile").click()

        toast = WebDriverWait(driver, IMPLICIT_WAIT).until(EC.visibility_of_element_located((By.ID, "toast")))
        assert "successfully" in toast.text
        print("✅ Settings saved with toast")

        # --- LOGOUT TEST ---
        print("\n📋 TESTING: LOGOUT")
        print("-" * 40)

        driver.find_element(By.LINK_TEXT, "📊 Dashboard").click()
        driver.find_element(By.ID, "logoutBtn").click()
        WebDriverWait(driver, IMPLICIT_WAIT).until(EC.presence_of_element_located((By.ID, "loginForm")))
        print("✅ Logout works")

        print("\n" + "=" * 60)
        print("🎉 ALL TESTS PASSED!")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        # Take screenshot on failure
        driver.save_screenshot("test_failure.png")
        print("📸 Screenshot saved as test_failure.png")
        raise

    finally:
        driver.quit()
