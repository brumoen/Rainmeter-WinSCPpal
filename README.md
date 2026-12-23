# Rainmeter WinSCPpal Skin

A Rainmeter skin for **WinSCP**, the companion to [Rainmeter PuTTYpal](https://github.com/brumoen/Rainmeter-PuTTYpal), which is a Rainmeter conversion of **PuTTYpal**, the Windows Sidebar gadget by Matt Dwyer.

It brings the same idea to WinSCP: a one-click list of your saved WinSCP sessions on the desktop, as a skin for current Windows versions.

### What it does
- Lists all your saved WinSCP sessions, read directly from the registry (`HKCU\Software\Martin Prikryl\WinSCP 2\Sessions`).
- Click a session to open WinSCP connected to it (`WinSCP.exe "<session>"`).
- The footer has a button to launch WinSCP itself and a refresh button.
- The list re-scans automatically (every 60 seconds by default) and updates when you add or remove a session in WinSCP.

### Settings
- Right-click the skin and choose **Edit settings** (opens `@Resources\Variables.inc`) to set the path to `WinSCP.exe` (`WinSCPPath`), the skin width, the refresh interval and the colours. Save, then choose **Refresh skin**.
- Your settings are kept when you upgrade, as long as the installer's "Backup skins" option stays on (the default). Upgrading from 1.1 resets them once, so note any changes first.

### Requirements
- Rainmeter 4.3 or later and WinSCP.

### Install
- Download the `.rmskin` package and open it. Rainmeter installs and loads the skin.

### Known limitations
- The "Default Settings" entry is hidden.
- Session names containing `#`, `[` or `]` may not display or launch correctly.
- Only sessions stored in the registry are listed. If WinSCP is set to store its settings in `WinSCP.ini`, those sessions are not shown.

Based on the original PuTTYpal gadget by Matt Dwyer. WinSCP is by Martin Prikryl.
