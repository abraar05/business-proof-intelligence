BUSINESS PROOF INTELLIGENCE 1.0.0
Windows desktop application
================================================================================

WHAT THIS IS
------------
Business Proof Intelligence (BPI) turns business evidence - invoices,
receipts, chat screenshots, bank slips and IMEI photos - into structured,
verified and auditable records. Every record keeps a permanent Proof ID and a
link back to the original evidence.

Everything runs on this computer. OCR is local. No image or record is sent
anywhere unless you deliberately enable cloud AI and give per-image consent.

SYSTEM REQUIREMENTS
-------------------
- Windows 10 version 1809 or newer, or Windows 11 (64-bit)
- Microsoft Edge WebView2 Runtime (included with Windows 11 and current Edge)
- 4 GB RAM minimum, 8 GB recommended
- 2 GB free disk space, plus room for your evidence
- No administrator rights are required

INSTALLED VERSION
-----------------
Run BPI-Setup-1.0.0.exe and follow the wizard. The application installs for the
current user only.

  Application:  %LOCALAPPDATA%\Programs\Business Proof Intelligence
  Your data:    %LOCALAPPDATA%\Business Proof Intelligence

Shortcuts are placed in the Start menu, with an optional desktop shortcut and
an optional start-at-sign-in shortcut.

Your data survives upgrades and uninstalling the application. Remove the
%LOCALAPPDATA%\Business Proof Intelligence folder yourself only when you are
certain you no longer need the database, evidence originals or exports.

PORTABLE VERSION
----------------
The BPI-Portable-1.0.0 folder is completely self-contained. Copy the whole
folder anywhere (including a USB drive) and run BPI.exe.

  - Keep the folder together. BPI.exe needs the _internal folder beside it.
  - The portable.flag file tells BPI to keep data inside this folder.
  - Do not run two copies from different locations at the same time.

Your data is written to these subfolders beside BPI.exe:

  database\     SQLite database
  storage\      evidence originals, derivatives and thumbnails
  exports\      generated Excel workbooks
  backups\      database backups
  logs\         application and desktop logs
  models\       optional OCR model cache
  tools\        bundled Tesseract OCR engine

FIRST RUN
---------
1. Double-click BPI.exe (or the Start-menu shortcut).
2. The splash screen starts the private local engine, then the workspace opens.
3. Open Import Manager and add a ZIP of evidence images.
4. Use Verification Workbench to confirm extracted records.
5. Use Reports & Exports to produce the 19-sheet Excel workbook.

The application window is a native desktop window. The local server binds only
to 127.0.0.1 on a random port and is not reachable from other computers.

OCR LANGUAGES
-------------
The bundled Tesseract 5.4 engine supports:

  English (eng)  |  Bengali (ben)  |  Simplified Chinese (chi_sim)

Choose the language in Settings & System. "Auto" detects the script first.
PaddleOCR is not bundled in this desktop edition (its CPU wheels add several
gigabytes); Tesseract provides the same local-only workflow.

BACKUPS
-------
Use the Backups page to create a database backup before large imports. The
portable build also lets you copy the whole folder as a snapshot. Close BPI
before copying a portable folder manually.

TROUBLESHOOTING
---------------
The window does not open
  Install the Microsoft Edge WebView2 Evergreen Runtime, then try again.
  Windows 11 normally already has it.

The window opens but shows "Workspace could not start"
  Open %LOCALAPPDATA%\Business Proof Intelligence\logs\desktop.log (installed)
  or logs\desktop.log (portable). Close any stale BPI process and retry.

Antivirus warning
  The executable is unsigned. A locally built application can trigger a
  SmartScreen or antivirus reputation prompt. Verify the SHA-256 hashes in
  BUILD-INFO.txt and allow the app if you trust this build.

Reset the workspace
  Close BPI first. Rename the database folder to database.old and start BPI
  again. A fresh database is created. Evidence originals are not deleted.

PRIVACY
-------
- Binds to loopback only.
- Cloud AI is off by default and requires explicit consent for each image.
- API keys, when used, are protected with Windows DPAPI.
- No telemetry, analytics or update service is included.

SUPPORT FILES
-------------
  logs\desktop.log       native launcher diagnostics
  logs\app.log           structured application log (rotating)
  THIRD-PARTY-NOTICES.txt
  BUILD-INFO.txt         version, build time and SHA-256 manifest

Business Proof Intelligence 1.0.0
