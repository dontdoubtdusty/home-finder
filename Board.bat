@echo off
rem Opens the task board (claude\board.md) for reading: VS Code if installed (Ctrl+Shift+V shows it formatted), else Notepad.
rem Claude keeps the board; it is plain Markdown.
where code >nul 2>nul && (call code "%~dp0claude\board.md" & exit /b)
notepad "%~dp0claude\board.md"
