DesktopPet Release FolderDesktopPet release files



Contents:Files in this folder:

- main.exe : The single-file application built by PyInstaller.- main.exe            : Copy of the PyInstaller-built executable (single-file) named main.exe

- app.ico  : Application icon used for shortcuts and EXE.- assets\             : Optional assets folder; includes pet gifs and resources

- assets/  : GIFs and pet assets (minion, dog, ...).- reminders.json      : Optional starter reminders file

- reminders.json : Optional starter reminders file.

How to build the installer:

Install using the included installer produced from setup.iss.1. Install Inno Setup on Windows: https://jrsoftware.org/isinfo.php

2. Edit the installer.iss file in the project root if needed.
3. Run the Inno compiler: "ISCC.exe d:\Pet\installer.iss"

Notes:
- If you want the installer to use a custom icon, place an .ico file in this folder and update installer.iss.
- For per-user installs (no UAC), set PrivilegesRequired=none in installer.iss.
