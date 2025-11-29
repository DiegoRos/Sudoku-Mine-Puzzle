from SudokuMine import SudokuMine
import os
import logging
import argparse
import sys
import copy
from typing import List, Tuple

def solve(sudoku_mine: SudokuMine):
    """Solves the Sudoku Mine problem using backtracking search.
    Args:
        sudoku_mine: An instance of the SudokuMine class representing the problem.
    Returns:
        A tuple containing the a boolean depicting if the solution was found,
        depth of the solution and the number of nodes generated.
    """
    nodes_generated = 0
    is_solved, depth, nodes_generated = backtracking_search(sudoku_mine, 0, nodes_generated)
    return is_solved, depth, nodes_generated

def backtracking_search(sudoku_mine: SudokuMine, depth: int, nodes_generated: int) -> Tuple[bool, int, int]:
    """Performs backtracking search to find a solution for the Sudoku Mine problem.
    Args:
        sudoku_mine: An instance of the SudokuMine class representing the problem.
        assignment: A dictionary representing the current assignment of variables.
        depth: The current depth of the search tree.
        nodes_generated: The number of nodes generated so far.
    Returns:
        A tuple containing the a boolean depicting if the solution was found,
        depth of the solution and the number of nodes generated.
    """
    if sudoku_mine.is_complete():
        return True, depth, nodes_generated
    
    var = sudoku_mine.select_unassigned_variable()
    for value in sudoku_mine.get_domain(var):
        if sudoku_mine.is_consistent(var, value):
            sudoku_mine.assign(var, value)
            nodes_generated += 1

            # Save previous domains and constrains to restore after backtracking
            previous_domains = copy.deepcopy(sudoku_mine.domains)
            previous_constraints = copy.deepcopy(sudoku_mine.numbered_cells)
            
            # Run forward checking inferencing to prune the search space
            inference_result = sudoku_mine.inference(var, value, sudoku_mine.assignment)
            if inference_result is not None:
                result, solution_depth, nodes_generated = backtracking_search(sudoku_mine, depth + 1, nodes_generated)
                if result:
                    return result, solution_depth, nodes_generated

                # Restore the previous domains and constraints before backtracking
                sudoku_mine.domains = previous_domains
                sudoku_mine.constraints = previous_constraints

            # Unassign the variable to backtrack
            sudoku_mine.unassign(var)
        
    return False, -1, nodes_generated

def read_input_file(file_path: str) -> List[List[int]]:
    """Reads the input file and returns the Sudoku Mine board as a 2D list.
    Args:
        file_path: The path to the input file.
    Returns:
        A 2D list representing the Sudoku Mine board, where 0 represents an empty cell and 1-8 represent numbered cells with constraints.
    """
    board = []
    with open(file_path, 'r') as f:
        for line in f:
            row = list(map(int, line.strip().split()))
            board.append(row)
    return board

def save_output(file_path: str, solution: List[List[int]], depth: int, nodes_generated: int):
    """Saves the solution to the output file.
    Args:
        file_path: The path to the output file.
        solution: A 2D list representing the solved Sudoku Mine board.
        depth: The depth of the solution.
        nodes_generated: The number of nodes generated during the search.
    """
    with open(file_path, 'w') as f:
        f.write(f"{depth}\n{nodes_generated}\n")
        for row in solution:
            f.write(' '.join(str(cell) for cell in row) + '\n')

def main():
    parser = argparse.ArgumentParser(description="Sudoku Mine Solver")
    parser.add_argument("data_folder", help="Folder containing data.")
    parser.add_argument("-i", "--input", required=True,
                       help="Target input file to process (e.g., 'input1.txt').")
    parser.add_argument("-o", "--output", required=False, help="Ouptut file name.")
    parser.add_argument("-v", "--verbose", action="store_true", default=False,
                       help="Enable verbose output.")
    
    args = parser.parse_args()
    if args.verbose:
        logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
    else:
        logging.basicConfig(level=logging.INFO, format='%(message)s')

    root_folder = args.data_folder
    input_file = args.input
    input_path = os.path.join(root_folder, input_file)
    
    if not os.path.exists(input_path):
        logging.error(f"Input file '{input_path}' does not exist.")
        sys.exit(1)

    logging.info(f"Processing input file: {input_path}")
    
    board = read_input_file(input_path)

    sudoku_mine = SudokuMine(board)
    logging.debug(f"Sudoku Mine representation:\n{sudoku_mine}")

    logging.info("Solving the Sudoku Mine problem...")
    solution_found, solution_depth, nodes_generated = solve(sudoku_mine)

    # if not solution_found:
    #     logging.info("No solution found.")
    #     return

    solved_board = sudoku_mine.get_mine_board()
    logging.info(f"Solution found at depth {solution_depth} with {nodes_generated} nodes generated.")
    for row in solved_board:
        logging.info(' '.join(str(cell) for cell in row))
    
    
    if args.output:
        output_path = os.path.join(root_folder, args.output)
    else:
        output_path = os.path.join(root_folder, "output.txt")

    logging.info(f"Results saved to: {output_path}")
    save_output(output_path, solved_board, solution_depth, nodes_generated)


if __name__ == "__main__":
    main()
    pass

    