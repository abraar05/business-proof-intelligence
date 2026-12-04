BUSINESS PROOF INTELLIGENCE 1.0.0
Windows release package
================================================================================

CONTENTS
--------
  BPI-Portable-1.0.0\      Portable desktop application. Run BPI.exe.
  BPI-Setup-1.0.0.exe      Per-user Windows installer.
  BUILD-INFO.txt           Build timestamp, size and SHA-256 hashes.
  README-FIRST.txt         This file.

QUICK START
-----------
Portable:
  1. Copy the whole BPI-Portable-1.0.0 folder to a writable location.
  2. Run BPI.exe.
  3. Wait for the splash screen to hand over to the workspace.

Installed:
  1. Run BPI-Setup-1.0.0.exe.
  2. Follow the wizard. No administrator rights are required.
  3. Launch BPI from the Start menu or the optional desktop shortcut.

The installer places the program in
  %LOCALAPPDATA%\Programs\Business Proof Intelligence
and user data in
  %LOCALAPPDATA%\Business Proof Intelligence

The portable edition keeps data inside its own folder, beside BPI.exe.

WHAT IT DOES
------------
BPI converts invoices, receipts, payment screenshots, chat histories and IMEI
photos into structured, verified records. Every record is traceable to a
permanent Proof ID and the original evidence. OCR is local. The app binds only
to 127.0.0.1, and cloud AI is disabled unless explicitly enabled and consented
to per image.

The desktop window uses Microsoft Edge WebView2. Windows 11 includes it; if
the window does not open on an older PC, install the WebView2 Evergreen
Runtime from Microsoft and start BPI again.

Full instructions, data locations, backup advice and troubleshooting are in
WINDOWS-README.txt inside the portable folder and installation directory.

VERIFYING THE BUILD
-------------------
Use BUILD-INFO.txt to compare the SHA-256 of BPI.exe and the installer with
Get-FileHash:

  Get-FileHash BPI-Setup-1.0.0.exe -Algorithm SHA256

The executable is not code-signed. Windows SmartScreen may ask for confirmation
the first time it runs.

Business Proof Intelligence 1.0.0
