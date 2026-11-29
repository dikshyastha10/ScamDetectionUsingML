# Banking Scam Alert — Clone and Run Guide

This guide explains how another person can clone the **Banking Scam Alert / Nepal SMS Shield** repository and run it on a Windows computer using PowerShell.

> **Important:** The project in this repository uses **Flask**, not Streamlit. Its web application starts from `app/app.py` and normally opens at `http://127.0.0.1:5000`.

## 1. What you need before starting

Install these tools:

1. **Git for Windows** — https://git-scm.com/download/win
2. **64-bit Python 3.11 or newer** — https://www.python.org/downloads/

The project pins `scikit-learn==1.9.1`, which requires Python 3.11 or newer ([scikit-learn 1.9.1 release information](https://pypi.org/project/scikit-learn/1.9.1/)). During the Python installation, enable **Add Python to PATH** if the installer offers that option.

After installing Git and Python, close and reopen PowerShell, then check that they are available:

```powershell
git --version
python --version
```

The Python version should be **3.11 or newer**. If the `python` command is not found, try:

```powershell
py --version
py --list
```

If Python 3.11 or newer is not installed, install it before continuing.

## 2. Clone the repository

1. Open the project on GitHub.
2. Click **Code** and copy the HTTPS clone URL.
3. Open PowerShell and move to the folder where you want to keep the project. For example:

```powershell
cd "$HOME\Documents"
```

4. Clone the repository. Replace the example URL with the actual HTTPS URL copied from GitHub:

```powershell
git clone https://github.com/USERNAME/REPOSITORY.git
```

5. Enter the folder created by Git. Replace `REPOSITORY` with the actual folder name:

```powershell
cd .\REPOSITORY
```

For example, if the cloned folder is named `banking-scam-alert-upgraded`, run:

```powershell
cd .\banking-scam-alert-upgraded
```

Do not type the placeholder text literally. Use the real repository URL and folder name.

## 3. Check that you are in the project root

Run:

```powershell
Get-ChildItem
```

You should see items such as:

```text
app/
data/
models/
reports/
src/
tests/
requirements.txt
README.md
```

Make sure `requirements.txt` and the `app`, `models`, and `src` folders are visible before proceeding. All following commands should be run from this project root folder.

## 4. Create a virtual environment

A virtual environment keeps this project's Python packages separate from packages used by other Python projects.

Run:

```powershell
python -m venv .venv
```

If your computer uses the Python Launcher instead of the `python` command, and Python 3.11 is installed, you can use:

```powershell
py -3.11 -m venv .venv
```

If you installed a different supported version, replace `3.11` with that version (for example, `3.12`).

This creates a `.venv` folder. It does not change the project's source code.

## 5. Activate the virtual environment

In PowerShell, run:

```powershell
.\.venv\Scripts\Activate.ps1
```

When activation works, the terminal prompt should begin with `(.venv)`.

### If PowerShell says that running scripts is disabled

This is a Windows PowerShell execution-policy restriction. To allow activation only in the current PowerShell window, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
```

Then activate the environment again:

```powershell
.\.venv\Scripts\Activate.ps1
```

The `Process` scope applies only to the current PowerShell process. Close that terminal to end the temporary setting.

### Alternative: use the virtual environment without activating it

Activation is optional. You can run the virtual environment's Python directly instead:

```powershell
.\.venv\Scripts\python.exe --version
```

If you use this alternative, use the full `\.venv\Scripts\python.exe` path in the install, test, and run commands below.

## 6. Install the required Python packages

With the virtual environment activated, update pip:

```powershell
python -m pip install --upgrade pip
```

Then install the dependencies listed in `requirements.txt`:

```powershell
python -m pip install -r requirements.txt
```

This installs the versions and package requirements declared by the project, including Flask, pandas, NumPy, joblib, Matplotlib, pytest, and the pinned scikit-learn version.

The installation requires an internet connection. It may take a few minutes depending on connection speed.

## 7. Check the installation and model file

Check the installed scikit-learn version:

```powershell
python -c "import sklearn; print(sklearn.__version__)"
```

The expected version for this project is:

```text
1.9.1
```

Also check that the saved model file exists:

```powershell
Test-Path .\models\scam_model.joblib
```

The expected result is:

```text
True
```

If the result is `False`, check that the repository was cloned completely and that you are in the project root directory.

## 8. Run the application

Start the Flask application from the project root:

```powershell
python app\app.py
```

If it starts successfully, leave this PowerShell window open while using the application.

Open a browser and visit:

**http://127.0.0.1:5000**

To stop the application, return to PowerShell and press **Ctrl + C**.

## 9. Try the main features

The application includes these sections:

- **Scanner:** submit an SMS, email text, or URL for analysis.
- **Dashboard:** view scan totals and recent activity.
- **History:** search and filter previous scans, then export filtered records to CSV.
- **Model Performance:** inspect the stored evaluation metrics and model comparison.
- **Scam Guide / Intelligence:** review Nepal-relevant scam patterns and safety information.

Use fictional example messages for testing. Do not enter real OTPs, passwords, PINs, full account numbers, or private SMS messages.

The application creates a local SQLite database at `app/scans.db` when it runs. The database stores scan history on that computer. Do not share this database or exported history if it contains personal messages or sender information.

## 10. Run the project tests (optional but recommended)

With the virtual environment activated, run this command from the project root:

```powershell
python -m pytest -q
```

Pytest will run the tests included in the `tests` folder. Review the output and resolve any reported failures before presenting or modifying the project.

## 11. Optional: retrain the machine learning model

You do **not** need to retrain the model just to run the application. The repository already includes a trained model at `models/scam_model.joblib`.

Only run the following commands when you intentionally want to regenerate the included dataset and train a new model. Run them from the project root, with the virtual environment activated:

```powershell
python data\gen_nepal.py
python -m src.build_dataset
python -m src.train
```

Retraining may replace the saved model and evaluation outputs. Keep a backup of the existing model and reports before doing this for a final presentation.

## 12. Common problems and fixes

### `python` is not recognized

Close and reopen PowerShell after installing Python. Try:

```powershell
py --version
py --list
```

If Python 3.11 or newer is installed, create the environment with the Python Launcher, for example:

```powershell
py -3.11 -m venv .venv
```

### `Activate.ps1 cannot be loaded because running scripts is disabled`

Run this in the current PowerShell window:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
.\.venv\Scripts\Activate.ps1
```

Or skip activation and call `\.venv\Scripts\python.exe` directly as described in Step 5.

### `No matching distribution found for scikit-learn==1.9.1`

Check that the active Python version is 3.11 or newer and that the virtual environment was created using that version:

```powershell
python --version
python -m pip --version
```

If it is older than 3.11, install a supported Python version, delete the `.venv` folder, recreate it, and reinstall the requirements. To delete the environment folder in PowerShell:

```powershell
Remove-Item -Recurse -Force .venv
```

Then repeat Steps 4–6.

### `ModuleNotFoundError` when starting the application

Make sure the virtual environment is active and install the requirements again:

```powershell
python -m pip install -r requirements.txt
```

Also make sure you are running the command from the project root, not from inside the `app` folder.

### The browser says that the site cannot be reached

Check that the PowerShell window running `python app\app.py` is still open and has not displayed an error. Confirm that you entered:

```text
http://127.0.0.1:5000
```

### Port 5000 is already in use

Another application may already be using that port. Close the other application that is using port 5000, then start this project again. Do not close the PowerShell window running the scam-detection application while testing it.

## 13. Important notes for anyone cloning the project

- Clone the repository; do not copy another developer's `.venv` folder. Each person should create their own virtual environment.
- Do not upload `.venv/` to GitHub. The dependencies are recreated from `requirements.txt`.
- Do not commit `app/scans.db`, exported scan-history CSV files, or real users' SMS messages.
- The current project is a Flask application. It is not started with `streamlit run`.
- The included Devanagari handling is limited; the bundled ML text model is not trained on a genuine Devanagari SMS corpus. Do not claim full Devanagari ML support until the model has been trained and evaluated with suitable labelled data.
- The Nepal-style test data included with the project is synthetic. Its metrics should not be presented as proof of real-world Nepal performance.

## Quick command summary for Windows PowerShell

After Git and Python 3.11+ are installed, the short version is:

```powershell
# Clone the repository (replace this URL with the real GitHub URL)
git clone https://github.com/USERNAME/REPOSITORY.git

# Enter the cloned folder (replace REPOSITORY with its actual folder name)
cd .\REPOSITORY

# Create and activate a virtual environment
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
.\.venv\Scripts\Activate.ps1

# Install dependencies
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# Run the application
python app\app.py
```

Then open **http://127.0.0.1:5000** in your browser.
