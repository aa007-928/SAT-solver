Input: 
-DIMAC CNF format
-First line starts with 'p cnf' followed by number of variables and clauses
-Every line thereafter ending with 0 is considered a clause
-Test files from practice benchmarks shared with the class along with files from SATLIB (adv_benchmarks) has been used. 

Script:
-DPLL.py for DPLL implementation.  
-adv_CDCL.py for CDCL with 2-watch literals 
-Both scripts use Argument Parser.
-To run use the command 'python DPLL.py <testfile> or python adv_CDCL.py <testfile>' 

Output:
-SAT/UNSAT output is printed out. If SAT then the assignment is also printed. Assignment: 1 for the positive literal and 0 for its negation 
-The result is saved in a log file along with execution time and memory usage
-(Printed output has been tested to be in the correct format using the format testing script shared with the class)


