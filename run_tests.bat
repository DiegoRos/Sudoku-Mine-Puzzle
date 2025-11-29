@echo off
setlocal

REM Check if a verbose flag is passed as the first argument
set "FLAGS="
if /i "%1"=="-v" (
set "FLAGS=-v"
echo Verbose mode enabled.
)

REM Check if the source file exists
if not exist "src\solve.py" (
echo Error: src\solve.py not found. Please ensure the file structure is correct.
exit /b 1
)

REM Run Test 1
echo --------------------------------------------------
echo Running Test 1...
python src\solve.py test -i input1.txt -o Output1.txt %FLAGS%
if %errorlevel% neq 0 echo Test 1 Failed.

REM Run Test 2 (Note capitalization Input2)
echo --------------------------------------------------
echo Running Test 2...
python src\solve.py test -i Input2.txt -o Output2.txt %FLAGS%
if %errorlevel% neq 0 echo Test 2 Failed.

REM Run Test 3 (Note capitalization Input3)
echo --------------------------------------------------
echo Running Test 3...
python src\solve.py test -i Input3.txt -o Output3.txt %FLAGS%
if %errorlevel% neq 0 echo Test 3 Failed.

echo --------------------------------------------------
echo All tests completed.
pause

@echo off
setlocal
