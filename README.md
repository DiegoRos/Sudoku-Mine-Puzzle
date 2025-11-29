# Sudoku Mine Solver

## Project Overview
This project implements a Constraint Satisfaction Problem (CSP) solver for the "Sudoku Mine" puzzle. The game board consists of a $9\times9$ grid divided into $3\times3$ non-overlapping blocks. The objective is to place mines on the board according to specific global and local constraints.

This implementation uses the **Backtracking Search** algorithm enhanced with **Forward Checking** inference and variable selection heuristics (MRV and Degree Heuristic).

## Prerequisites
* **Language:** Python 3.x
* **Dependencies:** Standard Python libraries only (`os`, `sys`, `argparse`, `copy`, `logging`, `typing`). No external `pip` installation is required.

## File Structure
* `solve.py`: The main entry point script that handles file I/O and initiates the search.
* `SudokuMine.py`: The class file defining the CSP formulation (variables, domains, constraints) and the solver logic.
* `Input/`: Directory containing input test files (e.g., `input1.txt`).
* `Output/`: Directory where solution files will be saved.

## Usage
The program is run from the command line. It requires the path to the data folder and the name of the input file.

### Command Syntax
```bash
python solve.py [data_folder] --input [input_filename] --output [output_filename]