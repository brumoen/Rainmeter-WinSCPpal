# Rainmaker WinSCPpal Skin

A Rainmeter skin for **WinSCP**, the companion to [Rainmaker PuTTYpal](https://github.com/brumoen/Rainmaker-PuTTYpal), which is a Rainmeter conversion of **PuTTYpal**, the Windows Sidebar gadget by Matt Dwyer.

It brings the same idea to WinSCP: a one-click list of your saved WinSCP sessions on the desktop, as a skin for current Windows versions.

### What it does
- Lists all your saved WinSCP sessions, read directly from the registry (`HKCU\Software\Martin Prikryl\WinSCP 2\Sessions`).
- Click a session to open WinSCP connected to it (`WinSCP.exe "<session>"`).
- The footer has a button to launch WinSCP itself and a refresh button.
- The list re-scans automatically (every 60 seconds by default) and updates when you add or remove a session in WinSCP.

### Settings
- Edit the variables at the top of `WinSCPpal.ini` to set the path to `WinSCP.exe` (`WinSCPPath`), the skin width, the refresh interval and the colours.

### Requirements
- Rainmeter 4.3 or later and WinSCP.

### Install
- Download the `.rmskin` package and open it. Rainmeter installs and loads the skin.

### Known limitations
- The "Default Settings" entry is hidden.
- Session names containing `#`, `[` or `]` may not display or launch correctly.
- Only sessions stored in the registry are listed. If WinSCP is set to store its settings in `WinSCP.ini`, those sessions are not shown.

Based on the original PuTTYpal gadget by Matt Dwyer. WinSCP is by Martin Prikryl.
