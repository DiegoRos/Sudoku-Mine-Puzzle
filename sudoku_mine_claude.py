"""
Author: Implementation based on CS 6613 Project 2

SudokuMine.py
- Implementation of the Sudoku Mine problem as a CSP.
- Each cell can either have a mine (1) or not have a mine (0).
"""

from typing import List, Dict, Set, Tuple, Optional
import logging


class SudokuMine:
    """
    Representation of the Sudoku Mine problem as a Constraint Satisfaction Problem.
    
    Variables: All empty cells (cells without numbers)
    Domain: {0, 1} for each variable (0 = no mine, 1 = mine)
    Constraints:
        1. Each row must have exactly 3 mines
        2. Each column must have exactly 3 mines
        3. Each 3x3 block must have exactly 3 mines
        4. Numbered cells must have exactly that many mines in their 8-neighbors
    """
    
    def __init__(self, board: List[List[int]]):
        """
        Initializes the Sudoku Mine CSP.
        
        Args:
            board: 9x9 grid where 0 = empty cell, 1-8 = numbered cell with constraint
        """
        self.initial_board = [row[:] for row in board]
        self.board_size = 9
        self.block_size = 3
        self.mines_per_unit = 3
        
        # Variables are positions (row, col) of cells that can have mines
        # (i.e., cells that don't have numbers)
        self.variables: List[Tuple[int, int]] = []
        
        # Numbered cells that impose constraints
        self.numbered_cells: List[Tuple[int, int, int]] = []
        
        # Domain for each variable: {0, 1}
        self.domains: Dict[Tuple[int, int], Set[int]] = {}
        
        # Current assignment
        self.assignment: Dict[Tuple[int, int], int] = {}
        
        # Initialize variables and domains
        self._initialize_variables()
        
        # Build constraint network
        self.constraints = self._build_constraints()
        
    def _initialize_variables(self):
        """Initialize variables, domains, and numbered cells."""
        for row in range(self.board_size):
            for col in range(self.board_size):
                cell_value = self.initial_board[row][col]
                
                if cell_value == 0:
                    # Empty cell - can have a mine
                    var = (row, col)
                    self.variables.append(var)
                    self.domains[var] = {0, 1}
                else:
                    # Numbered cell - constraint
                    self.numbered_cells.append((row, col, cell_value))
    
    def _get_neighbors(self, row: int, col: int) -> List[Tuple[int, int]]:
        """Get all 8-neighbors of a cell."""
        neighbors = []
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                nr, nc = row + dr, col + dc
                if 0 <= nr < self.board_size and 0 <= nc < self.board_size:
                    neighbors.append((nr, nc))
        return neighbors
    
    def _get_row_cells(self, row: int) -> List[Tuple[int, int]]:
        """Get all variable cells in a row."""
        return [(row, col) for col in range(self.board_size) 
                if (row, col) in self.variables]
    
    def _get_col_cells(self, col: int) -> List[Tuple[int, int]]:
        """Get all variable cells in a column."""
        return [(row, col) for row in range(self.board_size) 
                if (row, col) in self.variables]
    
    def _get_block_cells(self, block_row: int, block_col: int) -> List[Tuple[int, int]]:
        """Get all variable cells in a 3x3 block."""
        cells = []
        start_row = block_row * self.block_size
        start_col = block_col * self.block_size
        
        for row in range(start_row, start_row + self.block_size):
            for col in range(start_col, start_col + self.block_size):
                if (row, col) in self.variables:
                    cells.append((row, col))
        return cells
    
    def _build_constraints(self) -> Dict[Tuple[int, int], Set[Tuple[int, int]]]:
        """
        Build constraint network. Each variable maps to set of related variables.
        Two variables are neighbors if they share at least one constraint.
        """
        constraints = {var: set() for var in self.variables}
        
        # Row constraints
        for row in range(self.board_size):
            row_vars = self._get_row_cells(row)
            for var in row_vars:
                constraints[var].update(row_vars)
                constraints[var].discard(var)
        
        # Column constraints
        for col in range(self.board_size):
            col_vars = self._get_col_cells(col)
            for var in col_vars:
                constraints[var].update(col_vars)
                constraints[var].discard(var)
        
        # Block constraints
        for block_row in range(3):
            for block_col in range(3):
                block_vars = self._get_block_cells(block_row, block_col)
                for var in block_vars:
                    constraints[var].update(block_vars)
                    constraints[var].discard(var)
        
        # Numbered cell constraints
        for num_row, num_col, _ in self.numbered_cells:
            neighbor_vars = [n for n in self._get_neighbors(num_row, num_col) 
                           if n in self.variables]
            for var in neighbor_vars:
                constraints[var].update(neighbor_vars)
                constraints[var].discard(var)
        
        return constraints
    
    def is_consistent(self, var: Tuple[int, int], value: int) -> bool:
        """
        Check if assigning value to var is consistent with current assignment.
        """
        # Temporarily assign
        old_assignment = self.assignment.copy()
        self.assignment[var] = value
        
        row, col = var
        consistent = True
        
        # Check row constraint
        row_vars = self._get_row_cells(row)
        row_assigned = [v for v in row_vars if v in self.assignment]
        row_mines = sum(self.assignment[v] for v in row_assigned)
        row_unassigned = len(row_vars) - len(row_assigned)
        
        if row_mines > self.mines_per_unit:
            consistent = False
        elif row_mines + row_unassigned < self.mines_per_unit:
            consistent = False
        
        # Check column constraint
        if consistent:
            col_vars = self._get_col_cells(col)
            col_assigned = [v for v in col_vars if v in self.assignment]
            col_mines = sum(self.assignment[v] for v in col_assigned)
            col_unassigned = len(col_vars) - len(col_assigned)
            
            if col_mines > self.mines_per_unit:
                consistent = False
            elif col_mines + col_unassigned < self.mines_per_unit:
                consistent = False
        
        # Check block constraint
        if consistent:
            block_row, block_col = row // self.block_size, col // self.block_size
            block_vars = self._get_block_cells(block_row, block_col)
            block_assigned = [v for v in block_vars if v in self.assignment]
            block_mines = sum(self.assignment[v] for v in block_assigned)
            block_unassigned = len(block_vars) - len(block_assigned)
            
            if block_mines > self.mines_per_unit:
                consistent = False
            elif block_mines + block_unassigned < self.mines_per_unit:
                consistent = False
        
        # Check numbered cell constraints
        if consistent:
            for num_row, num_col, target in self.numbered_cells:
                neighbors = self._get_neighbors(num_row, num_col)
                neighbor_vars = [n for n in neighbors if n in self.variables]
                
                assigned_neighbors = [n for n in neighbor_vars if n in self.assignment]
                mines_count = sum(self.assignment[n] for n in assigned_neighbors)
                unassigned_count = len(neighbor_vars) - len(assigned_neighbors)
                
                if mines_count > target:
                    consistent = False
                    break
                elif mines_count + unassigned_count < target:
                    consistent = False
                    break
        
        # Restore assignment
        self.assignment = old_assignment
        return consistent
    
    def get_unassigned_variables(self) -> List[Tuple[int, int]]:
        """Get list of unassigned variables."""
        return [var for var in self.variables if var not in self.assignment]
    
    def is_complete(self) -> bool:
        """Check if assignment is complete."""
        return len(self.assignment) == len(self.variables)
    
    def get_solution_board(self) -> List[List[int]]:
        """Get the board with current assignment."""
        board = [row[:] for row in self.initial_board]
        for (row, col), value in self.assignment.items():
            board[row][col] = value
        return board
    
    def order_domains(self, var: Tuple[int, int]) -> List[int]:
        """Order the domain values for var using Least Constraining Value heuristic.
            Use the number of constraints that each value would impose on the neighbors as the tie breaker.
        Args:
            var: The variable for which to order the domain values.
        Returns:
            A list of domain values ordered by least constraining value."""
        if var not in self.domains:
            return []
        
        # Count how many constraints each value would impose on neighbors
        value_constraints = {}
        for value in self.domains[var]:
            count = 0
            for neighbor in self.constraints[var]:
                if neighbor not in self.assignment:
                    count += len(self.domains[neighbor])
            value_constraints[value] = count
        
        # Sort values by least constraining
        ordered_values = sorted(self.domains[var], key=lambda v: value_constraints[v])
        return ordered_values

    def forward_check(self, var: Tuple[int, int], value: int) -> bool:
        """Perform forward checking after assigning value to var."""
        # Temporarily assign
        old_assignment = self.assignment.copy()
        self.assignment[var] = value
        
        # Check consistency of neighbors
        for neighbor in self.constraints[var]:
            if neighbor not in self.assignment:
                for val in self.domains[neighbor]:
                    if not self.is_consistent(neighbor, val):
                        self.domains[neighbor].discard(val)
                
                if not self.domains[neighbor]:
                    # No valid values left for this neighbor
                    self.assignment = old_assignment
                    return False
        
        # Restore assignment
        self.assignment = old_assignment
        return True