@echo OFF

set SPORT=Tennis
start "Agent for bet365         " /B agent.bookmaker.bat bet365 %SPORT%
timeout 10 >nul
start "Agent for William Hill   " /B agent.bookmaker.bat "William Hill" %SPORT%
timeout 10 >nul
start "Agent for Interwetten    " /B agent.bookmaker.bat Interwetten %SPORT%
