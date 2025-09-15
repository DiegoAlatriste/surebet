@echo OFF
:: Two parameters
::  %1  -> bookmaker
::  %2  -> sport

:: mode con: cols=120 lines=9000
cd ../python/agents
python bookmakeragent/invoker.py bookmaker=%1 sport=%2
:: exit
