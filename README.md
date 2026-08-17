🏥 MEDICARE HOSPITAL MANAGEMENT SYSTEM
======================================

QUICK START
-----------
1. Install dependencies:
   pip install -r requirements.txt

2. Run the server:
   python app.py

3. Open browser:
   http://127.0.0.1:5000

4. Login:
   Username: admin
   Password: admin123

FILES
-----
- app.py          : Flask server (run this)
- index.html      : Login page
- dashboard.html  : Dashboard with stats
- patients.html   : Patient management (CRUD + search)
- appointments.html: Appointment scheduling
- settings.html   : Profile & notification settings
- requirements.txt: Python dependencies
- README.txt      : This file

SELENIUM TESTING
----------------
Use http://127.0.0.1:5000 as your base URL.

Example:
    driver.get("http://127.0.0.1:5000")
    driver.find_element(By.ID, "username").send_keys("admin")
    driver.find_element(By.ID, "password").send_keys("admin123")
    driver.find_element(By.ID, "loginBtn").click()

IMPORTANT: Make sure the Flask server is running BEFORE you run Selenium tests.
