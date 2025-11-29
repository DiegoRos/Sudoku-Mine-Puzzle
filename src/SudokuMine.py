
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

        self.number_constraints = []
        for r in range(self.board_size):
            for c in range(self.board_size):
                val = self.initial_board[r][c]
                if val > 0: # Number constraint [cite: 9]
                    # Identify which VARIABLES are 8-neighbors of this cell
                    affected_vars = []
                    for dr in [-1, 0, 1]:
                        for dc in [-1, 0, 1]:
                            if dr==0 and dc==0: continue
                            nr, nc = r+dr, c+dc
                            if 0 <= nr < 9 and 0 <= nc < 9:
                                if self.initial_board[nr][nc] == 0:
                                    affected_vars.append((nr, nc))
                    
                    self.number_constraints.append({
                        'type': 'number',
                        'r': r, 'c': c,
                        'target': val,
                        'scope': affected_vars
                    })

    def __repr__(self):
        """String representation of the Sudoku Mine board."""
        ret_string = ""
        # Get Initial board
        ret_string += "Initial Board:\n"
        ret_string += "\n".join(" ".join(str(cell) for cell in row) for row in self.initial_board)

        # Get current assignment
        ret_string += "\nCurrent Assignment:\n"
        board = self.get_solution_board()
        # Add board to return string
        ret_string += "\n".join(" ".join(str(cell) for cell in row) for row in board)

        # Variables amd their domains
        ret_string += "\nVariables: domain\n"
        for var in self.variables:
            ret_string += f"{var}: {self.domains[var]}\n"

        # Constraints
        ret_string += "\Variables: Constraints\n"
        for var, neighbors in self.constraints.items():
            ret_string += f"{var}: {neighbors}\n"

        return ret_string
        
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
        """Get all 8-neighbors of a cell.
            Does not wrap around the edges of the board.
        """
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
    
    def _get_block_index(self, r, c):
        return (r // 3) * 3 + (c // 3)
    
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
    
    def get_domain(self, var: Tuple[int, int]) -> List[int]:
        """Get the current domain of a variable."""
        domain = self.domains.get(var, [])

        # Return reverse sorted domain to prioritize placing mines (1) first
        return sorted(domain, reverse=True)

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
    
    def get_mine_board(self) -> List[List[int]]:
        """Get the board with only mines (1) and empty cells (0)."""
        board = [[0 for _ in range(self.board_size)] for _ in range(self.board_size)]
        for (row, col), value in self.assignment.items():
            if value == 1:
                board[row][col] = 1
        return board
    
    def assign(self, var: Tuple[int, int], value: int):
        """Assign value to var."""

        # Add to assignment dictionary
        self.assignment[var] = value

    def unassign(self, var: Tuple[int, int]):
        """Unassign var."""
        if var in self.assignment:
            del self.assignment[var]

    def select_unassigned_variable(self) -> Optional[Tuple[int, int]]:
        """
        Implements MRV and Degree Heuristic.
        1. Minimum Remaining Values (smallest domain size).
        2. Degree Heuristic (most constraints on other unassigned variables).
        """
        unassigned = [v for v in self.variables if v not in self.assignment]
        
        # MRV: Find min domain size
        min_domain_size = float('inf')
        mrv_candidates = []
        
        for var in unassigned:
            d_size = len(self.domains[var])
            if d_size < min_domain_size:
                min_domain_size = d_size
                mrv_candidates = [var]
            elif d_size == min_domain_size:
                mrv_candidates.append(var)
        
        if len(mrv_candidates) == 1:
            return mrv_candidates[0]
            
        # Degree Heuristic (Tie-breaker)
        # "Two or more variables are neighbors if they share one or more common constraints" 
        # We select the variable involved in the largest number of constraints on other UNASSIGNED variables.
        best_var = None
        max_degree = -1
        
        for var in mrv_candidates:
            degree = self.calculate_degree(var, self.assignment)
            if degree > max_degree:
                max_degree = degree
                best_var = var
                
        return best_var

    def calculate_degree(self, var, assignment):
        """
        Calculates how many other unassigned variables share a constraint with 'var'.
        Constraints: Row, Col, Block, and Numbered Neighbors.
        """
        r, c = var
        constraints_count = 0
        unassigned_vars = set(v for v in self.variables if v not in assignment and v != var)
        
        for other_var in unassigned_vars:
            or_r, or_c = other_var
            shares_constraint = False
            
            # Row, Col, Block Constraint
            if r == or_r: shares_constraint = True
            elif c == or_c: shares_constraint = True
            elif self._get_block_index(r, c) == self._get_block_index(or_r, or_c): shares_constraint = True
            
            # Numbered Cell Constraint check
            # Check if both variables are neighbors of the SAME numbered cell
            if not shares_constraint:
                # Get all numbered neighbors of 'var'
                var_neighbors_8 = self._get_neighbors(r, c)
                numbered_neighbors_of_var = [n for n in var_neighbors_8 if n in self.numbered_cells]
                
                # Check if 'other_var' is also a neighbor of any of those numbered cells
                for num_cell in numbered_neighbors_of_var:
                    num_r, num_c = num_cell
                    # Is other_var adjacent to this numbered cell?
                    if abs(num_r - or_r) <= 1 and abs(num_c - or_c) <= 1:
                        shares_constraint = True
                        break
            
            if shares_constraint:
                constraints_count += 1
                
        return constraints_count
        

    def inference(self, var, value, assignment) ->  dict[Tuple[int, int], List[int]]:
        """
        Propagates the effects of assigning 'var'.
        Modifies domains of neighbors in same row, column, and box.
        Returns a dict of pruned values { variable: [values_removed] } or None if failure.
        """
        pruned = {} # Record of what we removed to allow restoration
        
        # We need to check all constraints that involve 'var'
        # 1. Global (Row, Col, Block)
        # 2. Local (Number constraints)
        
        # List of scopes to check
        scopes_to_check = []
        
        r, c = var
        scopes_to_check.append(('row', self._get_row_cells(r), 3))
        scopes_to_check.append(('col', self._get_col_cells(c), 3))
        scopes_to_check.append(('block', self._get_block_cells(r, c), 3))
        
        # Add relevant number constraints
        for nc in self.number_constraints:
            if var in nc['scope']:
                scopes_to_check.append(('number', nc['scope'], nc['target']))

        # Perform Forward Checking on these scopes
        for type_, scope, limit in scopes_to_check:
            # Calculate current sum and count of unassigned variables
            current_mines = 0
            unassigned_vars = []
            
            for v_check in scope:
                if v_check in assignment:
                    current_mines += assignment[v_check]
                else:
                    unassigned_vars.append(v_check)
            
            # Constraint Logic:
            remaining_limit = limit - current_mines
            
            # If we exceeded the limit, this is a failure (should be caught by is_consistent, but FC covers it)
            if remaining_limit < 0:
                return None 

            # Forward Checking Logic:
            # Case A: We have placed all allowed mines. All remaining unassigned MUST be 0.
            if remaining_limit == 0:
                for uv in unassigned_vars:
                    if 1 in self.domains[uv]:
                        # Prune 1
                        self.domains[uv].remove(1)
                        if uv not in pruned: pruned[uv] = []
                        pruned[uv].append(1)
                        if not self.domains[uv]: return None # Domain empty -> Failure

            # Case B: The number of remaining empty spots equals the mines needed. All MUST be 1.
            elif remaining_limit == len(unassigned_vars):
                for uv in unassigned_vars:
                    if 0 in self.domains[uv]:
                        # Prune 0
                        self.domains[uv].remove(0)
                        if uv not in pruned: pruned[uv] = []
                        pruned[uv].append(0)
                        if not self.domains[uv]: return None # Domain empty -> Failure

        return pruned
    
    def propagate_constraint_update(self, var, value):
        """
        Updates the numbered cells on the board based on the assignment.
        If a mine (1) is placed, we decrement the count of all 
        numbered 8-neighbors.
        """
        if value == 1:
            r, c = var
            neighbors = self._get_neighbors(r, c)
            for n in neighbors:
                if n in self.numbered_cells:
                    # Reduce the required count for this neighbor
                    # because one mine has just been placed next to it.
                    self.numbered_cells[n] -= 1

        self._build_constraints()  # Rebuild constraints after updating numbered cells

    def undo_constraint_update(self, var, value):
        """
        Restores the numbered cells on the board based on the unassignment.
        If a mine (1) is removed, we increment the count of all 
        numbered 8-neighbors.
        """
        if value == 1:
            r, c = var
            neighbors = self._get_neighbors(r, c)
            for n in neighbors:
                if n in self.numbered_cells:
                    # Increase the required count for this neighbor
                    # because one mine has just been removed from next to it.
                    self.numbered_cells[n] += 1

        self._build_constraints()  # Rebuild constraints after updating numbered cells
    