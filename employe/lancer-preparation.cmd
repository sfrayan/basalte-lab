@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0preparer-employe.ps1"
if errorlevel 1 pause
