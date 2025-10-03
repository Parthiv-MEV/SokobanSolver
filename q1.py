"""
sudoku_solver.py

Implement the function `solve_sudoku(grid: List[List[int]]) -> List[List[int]]` using a SAT solver from PySAT.
"""

from pysat.formula import CNF
from pysat.solvers import Solver
from typing import List

def decode_model(model):
    grid=[[0 for _ in range(9)] for _ in range(9)]
    for x in model:
        if(x>0):
            i=(x-(x%100))//100
            val=x%10
            j=(x-val-i*100)//10
            grid[int(i-1)][int(j-1)]=int(val)
    return grid

        





def solve_sudoku(grid: List[List[int]]) -> List[List[int]]:
    """Solves a Sudoku puzzle using a SAT solver. Input is a 2D grid with 0s for blanks."""
    cnf=CNF()
    ten=range(1,10)
    for row_no in ten:
        for col_no in ten:
            
            # CELL CONSTRAINTS
            a=[]
            for val in ten:
                a.append(100*row_no+10*col_no+val)
            cnf.append(a)
            a=[]
            for val1 in ten:
                for val2 in ten:
                    if(val1!=val2):
                        cnf.append([-(100*row_no+10*col_no+val1),-(100*row_no+10*col_no+val2)])
        
    # ROWS CONSTRAINT
    for row in ten:
        for val in ten:
            a=[]
            for col in ten:
                a.append(100*row+10*col+val)
            cnf.append(a)
            a=[]
            
    # COL CONSTRAINT
    for col in ten:
        for val in ten:
            a=[]
            for row in ten:
                a.append(100*row+10*col+val)
            cnf.append(a)
            

    #BLOCKS CONSTRAINTS
    for row_group in [0,1,2]:
        for col_group in [0,1,2]:
            cells=[11,12,13,21,22,23,31,32,33]
            for i in ten:
                cells[i-1]+=row_group*30+col_group*3
            for num in ten:
                a=[]
                for cell in cells:
                    a.append(cell*10+num)
                cnf.append(a)
                a=[]

            
    #STARTING POSN
    for i in ten:
        for j in ten:
            if(grid[i-1][j-1]!=0):
                cnf.append([100*i+10*j+grid[i-1][j-1]])
        

    with Solver(name='glucose3') as solver:
        solver.append_formula(cnf.clauses)
        if solver.solve():
            model = solver.get_model()
            return decode_model(model)
        else:
            return []