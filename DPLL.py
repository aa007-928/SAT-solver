# DPLL

import time
from read_file import read_file
from lib import *
import argparse
import os
import tracemalloc

# config = {}

config = {
    'var_select_method' : 'random', # 'JW_2' or 'random'
    'pure_literal_op' : True # True or False
}

if config['var_select_method'] == 'random':
    var_select = random_method
elif config['var_select_method'] == 'JW_2':
    var_select = JW_2_side_method

def bcp(clauses, x):
  mod_clauses = []
  for clause in clauses:
    if x in clause: continue
    if -x in clause:
      new_clause = [var for var in clause if var != -x]
      if len(new_clause) == 0:
        return -1
      mod_clauses.append(new_clause)
    else:
      mod_clauses.append(clause)
  return mod_clauses

def pure_lit(clauses):
    counter = get_counter(clauses)
    assign = []
    pures = []  # [ x for x,y in counter.items() if -x not in counter ]
    for literal, times in counter.items():
        if -literal not in counter: pures.append(literal)
    for pure in pures:
        clauses = bcp(clauses, pure)
    assign += pures
    return clauses, assign

def unit_prop(clauses):
  assign = []
  unit_clauses = [clause for clause in clauses if len(clause)==1]
  while len(unit_clauses)>0:
    x = unit_clauses[0][0]
    clauses = bcp(clauses,x)  # return modified_clauses
    assign.append(x)
    if clauses == -1: #modified_clauses
      return -1,[]
    if not clauses: #modified_clauses
      return clauses, assign
    unit_clauses = [clause for clause in clauses if len(clause)==1] #over modified_clauses
  return clauses, assign  #modified_clauses

def backtrack(clauses, assign):
    if config['pure_literal_op']:
        clauses, pure_assign = pure_lit(clauses)
    clauses, unit_assign = unit_prop(clauses)
    assign += unit_assign
    if config['pure_literal_op']:
        assign += pure_assign
    if clauses == - 1:
        return []
    if not clauses:
        return assign

    var = var_select(clauses)##########
    solution = backtrack(bcp(clauses, var), assign + [var])
    if not solution:
        solution = backtrack(bcp(clauses, -var), assign + [-var])
    return solution

def DPLL(fileName):
    tracemalloc.start()
    start = time.time()
    clauses, nvars = read_file(fileName)
    solution = backtrack(clauses,[])
    end = time.time()
    memory_usage = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    exe_time = end - start
    #print('Time:',exe_time)

    #outputRoot = 'adv_outputs/'
    #outFileName = outputRoot + 'SAT_DPLL_result #' + os.path.basename(fileName) + f' #{str(varChoice)} #{str(pureLit_choice)}'
    outFileName = 'SAT_DPLL_result.log'
    with open(outFileName, 'w') as out_file:
        out_file.write(f'file: {fileName}\n')
        #out_file.write(f'Config: {str(config)}\n')
        out_file.write(f'nVars: {str(nvars)}\n')
        if solution:
            #solution += [x for x in range(1, nvars + 1) if x not in solution and -x not in solution]
            solution.sort(key=lambda x: abs(x))
            print ('RESULT: SAT')
            solution_str = [ str(abs(x))+str('=1') if x>0 else str(abs(x))+str('=0') for x in solution]
            #print('ASSIGNMENT:',solution)
            print('ASSIGNMENT: ',*solution_str)
            out_file.write('Result: SAT \n')
            out_file.write(f'ASSIGNMENT: {str(solution)}\n')
        else:
            print ('RESULT: UNSAT')
            out_file.write('Result: UNSAT \n')
        
        out_file.write(f'Execution Time: {str(exe_time)}\n')
        out_file.write(f'Memory: {str(memory_usage)}\n')
        out_file.close()



if __name__ == '__main__':
  #fileName = '.\practice_benchmarks/aim-50-2_0-no-2.cnf'
  parser = argparse.ArgumentParser()
  parser.add_argument('fileName',help='I/P CNF file')
  args = parser.parse_args()
  DPLL(args.fileName)

  # root = './practice_benchmarks'
  # test_files = os.listdir(root)
  # test_files_path = [os.path.join(root,test_file) for test_file in test_files]
  # for fileName in test_files_path:
  #   for varChoice in ['random','JW_2']:
  #     for pureLit_choice in [True,False]:
  #       config['var_select_method'] = varChoice
  #       config['pure_literal_op'] = pureLit_choice

  #       if config['var_select_method'] == 'random':
  #         var_select = random_method
  #       elif config['var_select_method'] == 'JW_2':
  #         var_select = JW_2_side_method
  #       print('File: ',fileName)
  #       DPLL(fileName,varChoice,pureLit_choice)


  #DPLL(fileName)