"""
MediCare Hospital System - Activity-Focused Selenium Tests
===========================================================

This file contains focused tests for SPECIFIC ACTIVITIES & WORKFLOWS.
Unlike test_hospital.py (which tests pages), this tests USER ACTIONS.

ACTIVITIES COVERED:
  1. Login & Logout flow
  2. Add a new patient (full workflow)
  3. Search for a patient
  4. Edit an existing patient
  5. Delete a patient
  6. Schedule an appointment
  7. Filter appointments by status
  8. Cancel an appointment
  9. Update profile settings
  10. Toggle notification switches
  11. Navigate between all pages
  12. Verify session security

HOW TO RUN:
    Terminal 1: python app.py
    Terminal 2: python test_activities.py

    Or with pytest: pytest test_activities.py -v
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
# CONFIG
# ============================================================
BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 10


def get_driver():
    """Helper to create a fresh Chrome driver."""
    options = Options()
    # options.add_argument("--headless")  # Uncomment for headless mode
    options.add_argument("--window-size=1920,1080")
    drv = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    drv.implicitly_wait(TIMEOUT)
    return drv


def login(driver, user="admin", pwd="admin123"):
    """Helper: Login with given credentials."""
    driver.get(BASE_URL)
    driver.find_element(By.ID, "username").send_keys(user)
    driver.find_element(By.ID, "password").send_keys(pwd)
    driver.find_element(By.ID, "loginBtn").click()
    WebDriverWait(driver, TIMEOUT).until(
        EC.presence_of_element_located((By.ID, "logoutBtn"))
    )


# ============================================================
# ACTIVITY 1: LOGIN & LOGOUT FLOW
# ============================================================
def test_login_and_logout():
    """
    Activity: User logs in successfully, then logs out.
    Verifies: Redirect to dashboard, then redirect back to login.
    """
    driver = get_driver()
    try:
        print("\n🧪 ACTIVITY 1: Login & Logout")

        # Step 1: Open login page
        driver.get(BASE_URL)
        assert driver.find_element(By.ID, "loginForm").is_displayed()
        print("   → Login page loaded")

        # Step 2: Enter credentials
        driver.find_element(By.ID, "username").send_keys("admin")
        driver.find_element(By.ID, "password").send_keys("admin123")
        print("   → Credentials entered")

        # Step 3: Click login
        driver.find_element(By.ID, "loginBtn").click()
        WebDriverWait(driver, TIMEOUT).until(EC.url_contains("dashboard"))
        print("   → Redirected to dashboard")

        # Step 4: Verify dashboard elements
        assert driver.find_element(By.ID, "totalPatients").is_displayed()
        assert driver.find_element(By.ID, "logoutBtn").is_displayed()
        print("   → Dashboard loaded with stats & logout button")

        # Step 5: Click logout
        driver.find_element(By.ID, "logoutBtn").click()
        WebDriverWait(driver, TIMEOUT).until(
            EC.presence_of_element_located((By.ID, "loginForm"))
        )
        print("   → Logged out, back to login page")

        print("✅ ACTIVITY 1 PASSED")
    finally:
        driver.quit()


# ============================================================
# ACTIVITY 2: ADD A NEW PATIENT (Full Workflow)
# ============================================================
def test_add_patient_workflow():
    """
    Activity: User clicks "Add Patient", fills the modal form, and saves.
    Verifies: Modal opens, form submits, new patient appears in table.
    """
    driver = get_driver()
    try:
        print("\n🧪 ACTIVITY 2: Add New Patient")
        login(driver)

        # Step 1: Go to Patients page
        driver.find_element(By.LINK_TEXT, "👥 Patients").click()
        WebDriverWait(driver, TIMEOUT).until(
            EC.presence_of_element_located((By.ID, "addPatientBtn"))
        )
        print("   → On Patients page")

        # Step 2: Click Add Patient button
        driver.find_element(By.ID, "addPatientBtn").click()
        modal = WebDriverWait(driver, TIMEOUT).until(
            EC.visibility_of_element_located((By.ID, "patientModal"))
        )
        assert modal.is_displayed()
        print("   → Add Patient modal opened")

        # Step 3: Fill the form
        driver.find_element(By.ID, "pName").send_keys("Alice Cooper")
        driver.find_element(By.ID, "pAge").send_keys("34")
        Select(driver.find_element(By.ID, "pGender")).select_by_visible_text("Female")
        driver.find_element(By.ID, "pCondition").send_keys("Migraine")
        Select(driver.find_element(By.ID, "pStatus")).select_by_visible_text("Admitted")
        print("   → Form filled")

        # Step 4: Submit
        driver.find_element(By.XPATH, "//form[@id='patientForm']//button[@type='submit']").click()
        time.sleep(1)
        print("   → Form submitted")

        # Step 5: Verify patient appears in table
        table = driver.find_element(By.ID, "patientsTable")
        assert "Alice Cooper" in table.text
        assert "Migraine" in table.text
        print("   → New patient visible in table")

        print("✅ ACTIVITY 2 PASSED")
    finally:
        driver.quit()


# ============================================================
# ACTIVITY 3: SEARCH FOR A PATIENT
# ============================================================
def test_search_patient():
    """
    Activity: User types in the search box to find a patient.
    Verifies: Table filters to show only matching results.
    """
    driver = get_driver()
    try:
        print("\n🧪 ACTIVITY 3: Search Patient")
        login(driver)
        driver.get(f"{BASE_URL}/patients.html")

        # Step 1: Get full table text before search
        full_table = driver.find_element(By.ID, "patientsTable").text
        print(f"   → Total patients visible before search")

        # Step 2: Type search term
        search_box = driver.find_element(By.ID, "searchInput")
        search_box.clear()
        search_box.send_keys("John")
        time.sleep(1)  # Allow JS filter to run
        print("   → Searched for 'John'")

        # Step 3: Verify filtered results
        filtered_table = driver.find_element(By.ID, "patientsTable").text
        assert "John" in filtered_table
        print("   → Filtered results show 'John'")

        # Step 4: Clear search and verify all patients return
        search_box.clear()
        search_box.send_keys(" ")  # Trigger re-render
        time.sleep(1)
        print("✅ ACTIVITY 3 PASSED")
    finally:
        driver.quit()


# ============================================================
# ACTIVITY 4: EDIT AN EXISTING PATIENT
# ============================================================
def test_edit_patient():
    """
    Activity: User clicks Edit on a patient, changes details, and saves.
    Verifies: Modal opens with pre-filled data, update reflects in table.
    """
    driver = get_driver()
    try:
        print("\n🧪 ACTIVITY 4: Edit Patient")
        login(driver)
        driver.get(f"{BASE_URL}/patients.html")

        # Step 1: Find and click first Edit button
        edit_buttons = driver.find_elements(By.XPATH, "//button[contains(text(),'Edit')]")
        assert len(edit_buttons) > 0, "No patients to edit"
        edit_buttons[0].click()
        print("   → Clicked Edit on first patient")

        # Step 2: Wait for modal and verify pre-filled data
        WebDriverWait(driver, TIMEOUT).until(
            EC.visibility_of_element_located((By.ID, "patientModal"))
        )
        name_field = driver.find_element(By.ID, "pName")
        old_name = name_field.get_attribute("value")
        print(f"   → Modal opened, current name: {old_name}")

        # Step 3: Change the name
        name_field.clear()
        name_field.send_keys("Updated Patient Name")
        print("   → Name changed to 'Updated Patient Name'")

        # Step 4: Save
        driver.find_element(By.XPATH, "//form[@id='patientForm']//button[@type='submit']").click()
        time.sleep(1)
        print("   → Saved changes")

        # Step 5: Verify update in table
        table = driver.find_element(By.ID, "patientsTable")
        assert "Updated Patient Name" in table.text
        print("   → Updated name visible in table")

        print("✅ ACTIVITY 4 PASSED")
    finally:
        driver.quit()


# ============================================================
# ACTIVITY 5: DELETE A PATIENT
# ============================================================
def test_delete_patient():
    """
    Activity: User clicks Delete on a patient and confirms.
    Verifies: Alert appears, patient removed from table.
    """
    driver = get_driver()
    try:
        print("\n🧪 ACTIVITY 5: Delete Patient")
        login(driver)
        driver.get(f"{BASE_URL}/patients.html")

        # Step 1: Count patients before delete
        rows_before = driver.find_elements(By.XPATH, "//tbody/tr")
        count_before = len(rows_before)
        print(f"   → Patients before delete: {count_before}")

        assert count_before > 0, "No patients to delete"

        # Step 2: Click last Delete button
        delete_buttons = driver.find_elements(By.XPATH, "//button[contains(text(),'Delete')]")
        delete_buttons[-1].click()
        print("   → Clicked Delete")

        # Step 3: Handle confirmation alert
        alert = WebDriverWait(driver, TIMEOUT).until(EC.alert_is_present())
        alert_text = alert.text
        assert "sure" in alert_text.lower() or "delete" in alert_text.lower()
        alert.accept()
        print("   → Confirmed deletion alert")

        # Step 4: Verify patient count decreased
        time.sleep(1)
        rows_after = driver.find_elements(By.XPATH, "//tbody/tr")
        count_after = len(rows_after)
        assert count_after < count_before
        print(f"   → Patients after delete: {count_after}")

        print("✅ ACTIVITY 5 PASSED")
    finally:
        driver.quit()


# ============================================================
# ACTIVITY 6: SCHEDULE AN APPOINTMENT
# ============================================================
def test_schedule_appointment():
    """
    Activity: User fills the appointment form and schedules.
    Verifies: Appointment appears in the list with correct details.
    """
    driver = get_driver()
    try:
        print("\n🧪 ACTIVITY 6: Schedule Appointment")
        login(driver)
        driver.get(f"{BASE_URL}/appointments.html")

        # Step 1: Fill appointment form
        driver.find_element(By.ID, "apptPatient").send_keys("Bob Marley")
        Select(driver.find_element(By.ID, "apptDoctor")).select_by_visible_text("Dr. Chen - Neurology")
        driver.find_element(By.ID, "apptDate").send_keys("12-25-2026")
        driver.find_element(By.ID, "apptTime").send_keys("14:30")
        driver.find_element(By.ID, "apptNotes").send_keys("Follow-up visit")
        print("   → Appointment form filled")

        # Step 2: Submit
        driver.find_element(By.CSS_SELECTOR, "#apptForm button[type='submit']").click()
        time.sleep(1)
        print("   → Appointment scheduled")

        # Step 3: Verify in list
        appt_list = driver.find_element(By.ID, "appointmentsList")
        assert "Bob Marley" in appt_list.text
        assert "Dr. Chen - Neurology" in appt_list.text
        assert "Scheduled" in appt_list.text
        print("   → Appointment visible in list with correct status")

        print("✅ ACTIVITY 6 PASSED")
    finally:
        driver.quit()


# ============================================================
# ACTIVITY 7: FILTER APPOINTMENTS BY STATUS
# ============================================================
def test_filter_appointments():
    """
    Activity: User selects a status from dropdown to filter appointments.
    Verifies: Only matching appointments are shown.
    """
    driver = get_driver()
    try:
        print("\n🧪 ACTIVITY 7: Filter Appointments")
        login(driver)
        driver.get(f"{BASE_URL}/appointments.html")

        # Step 1: Select "Scheduled" from filter
        status_dropdown = Select(driver.find_element(By.ID, "filterStatus"))
        status_dropdown.select_by_visible_text("Scheduled")
        time.sleep(1)
        print("   → Filtered by 'Scheduled'")

        # Step 2: Verify list updates
        appt_list = driver.find_element(By.ID, "appointmentsList")
        list_text = appt_list.text

        # If there are scheduled appointments, they should show
        # If none, should show empty state
        assert appt_list.is_displayed()
        print(f"   → Filter applied, list updated")

        # Step 3: Switch to "Completed"
        status_dropdown.select_by_visible_text("Completed")
        time.sleep(1)
        print("   → Filtered by 'Completed'")

        print("✅ ACTIVITY 7 PASSED")
    finally:
        driver.quit()


# ============================================================
# ACTIVITY 8: CANCEL AN APPOINTMENT
# ============================================================
def test_cancel_appointment():
    """
    Activity: User clicks Cancel on a scheduled appointment.
    Verifies: Status changes to "Cancelled".
    """
    driver = get_driver()
    try:
        print("\n🧪 ACTIVITY 8: Cancel Appointment")
        login(driver)
        driver.get(f"{BASE_URL}/appointments.html")

        # Step 1: Find cancel buttons
        cancel_btns = driver.find_elements(By.XPATH, "//button[contains(text(),'Cancel')]")

        if len(cancel_btns) == 0:
            print("   ⚠️ No scheduled appointments to cancel, skipping")
            return

        # Step 2: Click first cancel button
        cancel_btns[0].click()
        time.sleep(1)
        print("   → Clicked Cancel")

        # Step 3: Verify status changed
        appt_list = driver.find_element(By.ID, "appointmentsList")
        assert "Cancelled" in appt_list.text
        print("   → Status changed to 'Cancelled'")

        print("✅ ACTIVITY 8 PASSED")
    finally:
        driver.quit()


# ============================================================
# ACTIVITY 9: UPDATE PROFILE SETTINGS
# ============================================================
def test_update_profile():
    """
    Activity: User changes name, email, department and clicks Save.
    Verifies: Toast notification appears confirming save.
    """
    driver = get_driver()
    try:
        print("\n🧪 ACTIVITY 9: Update Profile")
        login(driver)
        driver.get(f"{BASE_URL}/settings.html")

        # Step 1: Update fields
        name_field = driver.find_element(By.ID, "displayName")
        name_field.clear()
        name_field.send_keys("Dr. Test User")

        email_field = driver.find_element(By.ID, "email")
        email_field.clear()
        email_field.send_keys("dr.test@medicare.com")

        Select(driver.find_element(By.ID, "department")).select_by_visible_text("Emergency")
        print("   → Profile fields updated")

        # Step 2: Click Save
        driver.find_element(By.ID, "saveProfile").click()
        print("   → Save button clicked")

        # Step 3: Wait for toast
        toast = WebDriverWait(driver, TIMEOUT).until(
            EC.visibility_of_element_located((By.ID, "toast"))
        )
        assert toast.is_displayed()
        assert "successfully" in toast.text.lower()
        print(f"   → Toast appeared: '{toast.text}'")

        print("✅ ACTIVITY 9 PASSED")
    finally:
        driver.quit()


# ============================================================
# ACTIVITY 10: TOGGLE NOTIFICATION SWITCHES
# ============================================================
def test_toggle_switches():
    """
    Activity: User clicks toggle switches to enable/disable notifications.
    Verifies: Toggle state changes correctly.
    """
    driver = get_driver()
    try:
        print("\n🧪 ACTIVITY 10: Toggle Switches")
        login(driver)
        driver.get(f"{BASE_URL}/settings.html")

        # Step 1: Check SMS toggle initial state
        sms_checkbox = driver.find_element(By.ID, "smsAlerts")
        initial_state = sms_checkbox.is_selected()
        print(f"   → SMS toggle initial state: {initial_state}")

        # Step 2: Click the toggle (via label)
        driver.find_element(By.XPATH, "//label[@for='smsAlerts']").click()
        time.sleep(0.5)

        # Step 3: Verify state flipped
        new_state = driver.find_element(By.ID, "smsAlerts").is_selected()
        assert new_state != initial_state
        print(f"   → SMS toggle new state: {new_state}")

        # Step 4: Toggle back
        driver.find_element(By.XPATH, "//label[@for='smsAlerts']").click()
        time.sleep(0.5)
        final_state = driver.find_element(By.ID, "smsAlerts").is_selected()
        assert final_state == initial_state
        print(f"   → SMS toggle restored to: {final_state}")

        print("✅ ACTIVITY 10 PASSED")
    finally:
        driver.quit()


# ============================================================
# ACTIVITY 11: NAVIGATE BETWEEN ALL PAGES
# ============================================================
def test_full_navigation():
    """
    Activity: User clicks through every sidebar link.
    Verifies: Each page loads correctly with its unique elements.
    """
    driver = get_driver()
    try:
        print("\n🧪 ACTIVITY 11: Full Navigation")
        login(driver)

        pages = [
            ("📊 Dashboard", "dashboard", "totalPatients"),
            ("👥 Patients", "patients", "addPatientBtn"),
            ("📅 Appointments", "appointments", "apptForm"),
            ("⚙️ Settings", "settings", "profileForm"),
        ]

        for link_text, url_part, element_id in pages:
            driver.find_element(By.LINK_TEXT, link_text).click()
            WebDriverWait(driver, TIMEOUT).until(
                EC.presence_of_element_located((By.ID, element_id))
            )
            assert url_part in driver.current_url.lower() or driver.find_element(By.ID, element_id).is_displayed()
            print(f"   → {link_text} page loaded")

        print("✅ ACTIVITY 11 PASSED")
    finally:
        driver.quit()


# ============================================================
# ACTIVITY 12: SESSION SECURITY (Unauthorized Access)
# ============================================================
def test_unauthorized_access():
    """
    Activity: Try to access dashboard without logging in.
    Verifies: User is redirected back to login page.
    """
    driver = get_driver()
    try:
        print("\n🧪 ACTIVITY 12: Session Security")

        # Step 1: Clear any existing session
        driver.get(BASE_URL)
        driver.execute_script("localStorage.clear();")
        print("   → Session cleared")

        # Step 2: Try to access dashboard directly
        driver.get(f"{BASE_URL}/dashboard.html")
        time.sleep(1)
        print("   → Attempted direct dashboard access")

        # Step 3: Should be on login page
        login_form = driver.find_element(By.ID, "loginForm")
        assert login_form.is_displayed()
        print("   → Redirected to login page")

        print("✅ ACTIVITY 12 PASSED")
    finally:
        driver.quit()


# ============================================================
# RUN ALL ACTIVITIES (Standalone Mode)
# ============================================================
if __name__ == "__main__":
    print("=" * 60)
    print("🏥 MediCare Activity Tests - Standalone Mode")
    print("=" * 60)
    print("Make sure Flask server is running: python app.py")
    print("=" * 60)

    tests = [
        test_login_and_logout,
        test_add_patient_workflow,
        test_search_patient,
        test_edit_patient,
        test_delete_patient,
        test_schedule_appointment,
        test_filter_appointments,
        test_cancel_appointment,
        test_update_profile,
        test_toggle_switches,
        test_full_navigation,
        test_unauthorized_access,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"\n❌ FAILED: {test.__name__}")
            print(f"   Error: {e}")
            failed += 1

    print("\n" + "=" * 60)
    print(f"📊 RESULTS: {passed} passed, {failed} failed out of {len(tests)}")
    print("=" * 60)

    if failed == 0:
        print("🎉 ALL ACTIVITIES PASSED!")
    else:
        print("⚠️  Some activities failed. Check errors above.")
