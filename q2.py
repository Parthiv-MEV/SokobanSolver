"""
Sokoban Solver using SAT (Boilerplate)
--------------------------------------
Instructions:
- Implement encoding of Sokoban into CNF.
- Use PySAT to solve the CNF and extract moves.
- Ensure constraints for player movement, box pushes, and goal conditions.

Grid Encoding:
- 'P' = Player
- 'B' = Box
- 'G' = Goal
- '#' = Wall
- '.' = Empty space
"""

from pysat.formula import CNF
from pysat.solvers import Solver

# Directions for movement
DIRS = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}


class SokobanEncoder:
    def __init__(self, grid, T):
        """
        Initialize encoder with grid and time limit.

        Args:
            grid (list[list[str]]): Sokoban grid.
            T (int): Max number of steps allowed.
        """
        self.grid = grid
        self.T = T
        self.M = len(grid)
        self.N = len(grid[0])

        self.M_digits=len(str(self.M))
        self.N_digits=len(str(self.N))

        self.box_multiplier=10**6
        self.x_multiplier=10**3
        self.y_multiplier=10**(2)
        self.master_mlt=10**4

        self.goals = []
        self.not_goals=[]
        self.boxes = []
        self.walls= []
        self.not_walls=[]
        self.player_start = None

        self.b=0

        # TODO: Parse grid to fill self.goals, self.boxes, self.player_start
        self._parse_grid()

        self.num_boxes = len(self.boxes)
        self.cnf = CNF()

    def _parse_grid(self):
        for i in range(self.M):
            for j in range(self.N):
                cell=self.grid[i][j]
                if(cell=="G"):
                    self.goals.append((i,j))
                else:
                    self.not_goals.append((i,j))
                if(cell=="P"):
                    self.player_start=(i,j)
                if(cell=="B"):
                    self.boxes.append((i,j))
                if(cell=="#"):
                    self.walls.append((i,j))
                else:
                    self.not_walls.append((i,j))
        self.b=len(self.boxes)





    # ---------------- Variable Encoding ----------------
    def var_player(self, x, y, t):
        """
        Variable ID for player at (x, y) at time t.

        """
        ans=(x*self.x_multiplier+y*self.y_multiplier+t+30*self.master_mlt)
        return ans

    def var_box(self, b, x, y, t):
        """ 
        Variable ID for box b at (x, y) at time t.
        """
        ans=(b*self.box_multiplier+x*self.x_multiplier+y*self.y_multiplier+t+50*self.master_mlt)
        return ans


    def posn(self, code):
        code=code-(code%(10**2))
        code=code%(10**4)
        return code

    def move(self,dir,t):
        if(dir=='l'):
            num=3
        elif(dir=='u'):
            num=2
        elif(dir=='d'):
            num=4
        else:
            num=1
        code=num*self.master_mlt+t
        return code

    
    # ---------------- Encoding Logic ----------------
    def encode(self):
        """
        Build CNF constraints for Sokoban:
        - Initial state
        - Valid moves (player + box pushes)
        - Non-overlapping boxes
        - Goal condition at final timestep
        """
        
        # TODO: Add constraints for:
        # 1. Initial conditions
        # 2. Player movement
        # 3. Box movement (push rules)
        # 4. Non-overlap constraints
        # 5. Goal conditions
        # 6. Other conditions
        pass

        #INITIAL CONDITIONS:
        player_start_code=self.var_player(self.player_start[0],self.player_start[1],0)
        box_codes=[]

        for b in range(self.num_boxes):
            box_codes.append(self.var_box(b,self.boxes[b][0],self.boxes[b][1],0))

        self.cnf.append([player_start_code])

        for code in box_codes:
            self.cnf.append([code])

        #PLAYER MOVEMENT

        for t in range(self.T):
            #BASIC MOVEMENT
            # MAN HAS TO MOVE
            self.cnf.append([
                            self.move("u",t),
                            self.move("d",t),
                            self.move("r",t),
                            self.move("l",t)
                            ])
            for(x,y) in self.not_walls:               
            #BOX CANT MOVE MORE THAN 1
                for b in range(self.num_boxes):

                    a=[-self.var_box(b,x,y,t), self.var_box(b,x,y,t+1)]

                    if((x,max(0,y-1))!=(x,y) and (x,max(0,y-1)) in self.not_walls):
                        a.append((self.var_box(b,x,max(0,y-1),t+1)))

                    if((x,min(y+1,self.N-1))!=(x,y) and (x,min(y+1,self.N-1)) in self.not_walls):
                        a.append((self.var_box(b,x,min(y+1,self.N-1),t+1)))       

                    if((min(x+1,self.M-1),y)!=(x,y) and (min(x+1,self.M-1),y) in self.not_walls):
                        a.append((self.var_box(b,min(x+1,self.M-1),y,t+1)))    

                    if((max(0,x-1),y)!=(x,y) and (max(0,x-1),y) in self.not_walls):
                        a.append((self.var_box(b,max(0,x-1),y,t+1)))

                    self.cnf.append(a)
                    

            for x in range(self.M):
                for y in range(self.N):       
                    if (x,y) in self.walls:
                        #MAN CANT BE IN WALL
                        self.cnf.append([-self.var_player(x,y,t)])

                    #MAN CANT BE IN BOX
                    a=[-self.var_player(x,y,t)]
                    for b in range(self.num_boxes):
                            a.append(-self.var_box(b,x,y,t))
                            self.cnf.append(a)
                            a=[-self.var_player(x,y,t)]
                    a=[]

                #EXACTLY 1 MOVEMENT PER TIME
                    #LEFT MEANS MOVEMENT VAR WILL UPDATE
                    if(y>0):
                        self.cnf.append([-self.var_player(x,y,t),
                                     -self.move("l",t),
                                     self.var_player(x,y-1,t+1)])
                        
                        self.cnf.append([-self.var_player(x,y,t),
                                     self.move("l",t),
                                    -self.var_player(x,y-1,t+1)])
                        
                    #RIGHT MEANS MOVEMENT WILL UPDATE
                    if(y<self.N-1):
                        self.cnf.append([-self.var_player(x,y,t),
                                     -self.move("r",t),
                                     self.var_player(x,y+1,t+1)])
                        
                        self.cnf.append([-self.var_player(x,y,t),
                                     self.move("r",t),
                                    -self.var_player(x,y+1,t+1)])
                        
                    #UP MEANS MOVEMENT WILL UPDATE
                    if(x>0):
                        self.cnf.append([-self.var_player(x,y,t),
                                     -self.move("u",t),
                                     self.var_player(x-1,y,t+1)])
                        
                        self.cnf.append([-self.var_player(x,y,t),
                                     self.move("u",t),
                                    -self.var_player(x-1,y,t+1)])
                        
                    #DOWN MEANS MOVEMENT WILL UPDATE
                    if(x<self.M-1):
                        self.cnf.append([-self.var_player(x,y,t),
                                     -self.move("d",t),
                                     self.var_player(x+1,y,t+1)])
                        
                        self.cnf.append([-self.var_player(x,y,t),
                                     self.move("d",t),
                                    -self.var_player(x+1,y,t+1)])
                    #BOXES PUSHING
                    if(y>0 and y<self.N-1):
                        for b in range(self.num_boxes):
                            self.cnf.append([
                            -self.var_box(b,x,y,t),
                            -self.var_player(x,y-1,t),
                            -self.var_player(x,y,t+1),
                            self.var_box(b,x,y+1,t+1)
                            ])

                        for b in range(self.num_boxes):
                            self.cnf.append([
                            -self.var_box(b,x,y,t),
                            -self.var_player(x,y+1,t),
                            -self.var_player(x,y,t+1),
                            self.var_box(b,x,y-1,t+1)
                            ])

                    if(x>0 and x<self.M-1):
                        for b in range(self.num_boxes):

                            self.cnf.append([
                            -self.var_box(b,x,y,t),
                            -self.var_player(x+1,y,t),
                            -self.var_player(x,y,t+1),
                            self.var_box(b,x-1,y,t+1)
                            ])

                        for b in range(self.num_boxes):
                            self.cnf.append([
                            -self.var_box(b,x,y,t),
                            -self.var_player(x-1,y,t),
                            -self.var_player(x,y,t+1),
                            self.var_box(b,x+1,y,t+1)
                            ])
                    
                    for b in range(self.num_boxes):

                        self.cnf.append([
                            -self.var_box(b,x,y,t),
                            -self.var_box(b,x,y+1,t+1),
                            self.move("r",t)
                        ])

                        self.cnf.append([
                            -self.var_box(b,x,y,t),
                            -self.var_box(b,x,y-1,t+1),
                            self.move("l",t)
                        ])
                        
                        self.cnf.append([
                            -self.var_box(b,x,y,t),
                            -self.var_box(b,x+1,y,t+1),
                            self.move("d",t)
                        ])
                        
                        self.cnf.append([
                            -self.var_box(b,x,y,t),
                            -self.var_box(b,x-1,y,t+1),
                            self.move("u",t)
                        ])

                        self.cnf.append([
                            -self.var_box(b,x,y,t),
                            self.var_box(b,x,y,t+1),
                            self.var_player(x,y,t+1)
                        ])


        
        #BOX CANT BE IN TWO PLACES AT ONCE
        for t in range(self.T+1):
            for b in range(self.num_boxes):
                for (x1,y1) in self.not_walls:
                    for(x2,y2) in self.not_walls:
                        if(x1!=x2 or y1!=y2):
                            self.cnf.append([
                                    -self.var_box(b,x1,y1,t),
                                    -self.var_box(b,x2,y2,t)
                            ])
            
            #BOX CANT BE IN ANOTHER BOX
            for x in range(self.M):
                for y in range(self.N):
                    for b1 in range(self.num_boxes):
                        for b2 in range(self.num_boxes):
                            if(b1!=b2):
                                self.cnf.append([
                                    -self.var_box(b1,x,y,t),
                                    -self.var_box(b2,x,y,t)
                                ])


            #PLAYER CANT BE IN TWO PLACES AT ONCE
            for x1 in range(self.M):
                 for x2 in range(self.M):
                     for y1 in range(self.N):
                         for y2 in range(self.N):
                             if(x1!=x2 or y1!=y2):
                                 self.cnf.append([
                                         -self.var_player(x1,y1,t),
                                         -self.var_player(x2,y2,t)
                                    ])
                                
        #AT THE END ALL BOXES SHOULD BE ON GOALS
        for b in range(self.num_boxes):
            for x in range(self.M):
                for y in range(self.N):
                    if(x,y) not in self.goals:
                        self.cnf.append([
                            -self.var_box(b,x,y,self.T)
                        ])


        for x in range(self.M):
            for t in range(self.T):
                self.cnf.append([
                    -self.var_player(x,0,t),
                    -self.move("l",t)
                ])

                self.cnf.append([
                    -self.var_player(x,self.N-1,t),
                    -self.move("r",t)
                ])

        for y in range(self.N):
            for t in range(self.T):
                self.cnf.append([
                    -self.var_player(0,y,t),
                    -self.move("u",t)
                ])

                self.cnf.append([
                    -self.var_player(self.M-1,y,t),
                    -self.move("d",t)
                ])


        return self.cnf


def decode(model, encoder):
    """
    Decode SAT model into list of moves ('U', 'D', 'L', 'R').

    Args:
        model (list[int]): Satisfying assignment from SAT solver.
        encoder (SokobanEncoder): Encoder object with grid info.

    Returns:
        list[str]: Sequence of moves.
    """
    T = encoder.T
    ans=["" for _ in range(T)]
    for p in model:
        if(p>0):
            dir=p//10000
            dir=dir%10
            t=p%100

            if(dir!=0 and t<T):
                ans[t]="U" if dir==2 else "D" if dir==4 else "R" if dir==1 else "L"

    return ans

def solve_sokoban(grid, T):
    """
    DO NOT MODIFY THIS FUNCTION.

    Solve Sokoban using SAT encoding.

    Args:
        grid (list[list[str]]): Sokoban grid.
        T (int): Max number of steps allowed.

    Returns:
        list[str] or "unsat": Move sequence or unsatisfiable.
    """
    encoder = SokobanEncoder(grid, T)
    cnf = encoder.encode()

    with Solver(name='g3') as solver:
        solver.append_formula(cnf)
        if not solver.solve():
            return -1

        model = solver.get_model()
        if not model:
            return -1

        return decode(model, encoder)

if __name__ == "__main__":
    # --- Your original tests (left as-is) ---
    print(solve_sokoban([['P', '.', '.'], ['.', 'B', '.'], ['.', '.', 'G']], 5))
    print(solve_sokoban([["P", ".", ".", ".", "."], [ ".", ".", ".", ".", "."], [ ".", ".","G", ".", "."], [ ".", ".", ".","B", "."], [ ".", ".", ".", ".", "."]], 11))
    print(solve_sokoban([["P", ".", ".", ".", ".", "."], [".", ".", ".", ".", ".", "."], [".", "B", ".", ".", "G", "."], [".", ".", ".", ".", ".", "."], [".", ".", "B", ".", ".", "G"], [".", ".", ".", ".", ".", "."]], 12))
    print(solve_sokoban([["#", "#", "#", "#", "#", "#"], ["#", "P", ".", ".", "G", "#"], ["#", ".", "B", ".", ".", "#"], ["#", ".", ".", ".", ".", "#"], ["#", "G", ".", "B", ".", "#"], ["#", "#", "#", "#", "#", "#"]], 10))
    print(solve_sokoban([["G", ".", ".", ".", ".", "G"], [".", ".", ".", ".", ".", "."], [".", "B", ".", ".", "B", "."], ["P", ".", ".", ".", ".", "."], [".", ".", ".", ".", ".", "."], [".", ".", ".", ".", ".", "."]], 15))
    print(solve_sokoban([[".", ".", ".", ".", ".", "."],
                        [".", "P", ".", ".", ".", "."],
                        [".", "B", ".", "B", ".", "."],
                        [".", ".", ".", ".", ".", "."], 
                        [".", "G", ".", "G", ".", "."], 
                        [".", ".", "B", ".", ".", "G"]], 16))
    print(solve_sokoban([['P', '.', '.'], ['.', 'G', '.'], ['.', '.', 'B']], 99))
    print(solve_sokoban([["#", "#", "#", "#", "#", "#", "#"],
                        ["#", "P", ".", "#", ".", ".", "#"], 
                        ["#", ".", "B", "#", "G", ".", "#"], 
                        ["#", ".", ".", "#", ".", ".", "#"], 
                        ["#", "G", ".", "B", ".", ".", "#"], 
                        ["#", "#", "#", "#", "#", "#","#"]],99))


