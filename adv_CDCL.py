# CDCL with 2 watched literals

import time
from read_file import read_file
from lib import *
import argparse
import tracemalloc

config = {
    'var_select_method' : 'JW_2', # JW_2
    'pure_literal_op' : True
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
    pures = []  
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
    clauses = bcp(clauses,x)  
    assign.append(x)
    if clauses == -1: 
      return -1,[]
    if not clauses: 
      return clauses, assign
    unit_clauses = [clause for clause in clauses if len(clause)==1] 
  return clauses, assign  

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

    var = var_select(clauses)
    solution = backtrack(bcp(clauses, var), assign + [var])
    if not solution:
        solution = backtrack(bcp(clauses, -var), assign + [-var])
    return solution

def DPLL(fileName):
    start = time.time()
    clauses, nvars = read_file(fileName)
    solution = backtrack(clauses,[])
    end = time.time()
    exe_time = end - start
    #print('Time:',exe_time)
    with open('SAT_result.log', 'w') as out_file:
        out_file.write(f'file: {fileName}\n')
        out_file.write(f'Config: {str(config)}\n')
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
            print ('UNSAT')
            out_file.write('Result: UNSAT \n')
        
        out_file.write(f'Execution Time: {str(exe_time)}\n')
        out_file.close()


def CDCL(fileName):
    clauses, nvars = read_file(fileName)

    M = []   
    decide_pos = []
    clauses, unit_assign = unit_prop(clauses)
    if clauses == - 1:
        return []       
    
    literal_watch,clauses_literal_watched = create_watchList(clauses,M,nvars) 

    Restart_count = Learned_count = Decide_count = Imp_count = 0

    while not all_vars_assigned(nvars,M) :             
        variable = JW_2_sided_method_pick(clauses,nvars,M)                       
        
        decide_pos.append(len(M))
        M.append(variable)

        conflict,literal_watch = two_watch_propogate(clauses,literal_watch,clauses_literal_watched,M,variable)         
        

        while conflict != -1 :
              

            Learned_c = Analyze_Conflict(M, conflict,decide_pos)  

            dec_level = add_learned_clause_to(clauses,literal_watch,clauses_literal_watched,Learned_c,M) 
            Learned_count += 1  
            jump_status,var,Imp_count = Backjump(M, dec_level, decide_pos,Imp_count)      

            if jump_status == -1:                                     # UNSAT
                return nvars,[],Learned_count,Imp_count
            M.append(var)                                             
            
            conflict,literal_watch = two_watch_propogate(clauses,literal_watch,clauses_literal_watched,M,var)


    return nvars,M,Learned_count,Imp_count


def create_watchList(clauses,M,nvars):          # Create the 2-literal watch data structure
    literal_watch = {}                    
    clauses_literal_watched = []          
    for i in range (-nvars,nvars+1):
        literal_watch[i] = []
    for i in range (0,len(clauses)):      
        newc = []
        first = 0
        for j in range(0,len(clauses[i])):
            if clauses[i][j] not in M and first==0:
                A = clauses[i][j]
                first=1
                continue
            if clauses[i][j] not in M and first==1:
                B = clauses[i][j]
                break
        newc.append(A)
        newc.append(B)
        clauses_literal_watched.append(newc)       
        literal_watch[A].append(i)                 
        literal_watch[B].append(i)
    return literal_watch,clauses_literal_watched


def two_watch_propogate(clauses,literal_watch,clauses_literal_watched,M,variable): 
    prop_list = [variable]             
    while len(prop_list) != 0 :        
        variable = prop_list.pop()     
        for affected_claus_num in reversed(literal_watch[-variable]) : 
            affected_claus = clauses[affected_claus_num][:]
            A = clauses_literal_watched[affected_claus_num][0]
            B = clauses_literal_watched[affected_claus_num][1]
            A_prev=A
            B_prev=B
            status,M,A,B,unit = check_status(affected_claus,M,A,B)    
            if status == "Unit" :
                prop_list.append(unit)
                M.append(unit)                                         
            elif status == "Unsatisfied":                              
                return affected_claus,literal_watch
                                                                       
            literal_watch [A_prev].remove(affected_claus_num)
            literal_watch [B_prev].remove(affected_claus_num)
            clauses_literal_watched[affected_claus_num][0] = A
            clauses_literal_watched[affected_claus_num][1] = B
            literal_watch [A].append(affected_claus_num)
            literal_watch [B].append(affected_claus_num)
            
    return -1,literal_watch   




if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('fileName',help='I/P CNF file')
    args = parser.parse_args()
    fileName=args.fileName

    tracemalloc.start()
    start = time.time()
    # fileName = '.\practice_benchmarks/aim-50-2_0-no-2.cnf'
    #print(CDCL(fileName))
    nvars,solution,count_Learned,count_Imp = CDCL(fileName)
    end = time.time()
    memory_usage = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    exe_time = end - start
    #print('Time:',exe_time)
    with open('SAT_CDCL_result.log', 'w') as out_file:
        out_file.write(f'file: {fileName}\n')
        out_file.write(f'nVars: {str(nvars)}\n')
        if len(solution) != 0:
            solution.sort(key=lambda x: abs(x))
            print ('RESULT: SAT')
            solution_str = [ str(abs(x))+str('=1') if x>0 else str(abs(x))+str('=0') for x in solution]
            #print('ASSIGNMENT:',solution)
            print('ASSIGNMENT: ',*solution_str)
            out_file.write('Result: SAT \n')
            out_file.write(f'ASSIGNMENT: {str(solution)}\n')
            #print(f'Learned Count: {count_Learned}\n Imp Count: {count_Imp}')
            out_file.write(f'Learned Count: {str(count_Learned)}\nImp Count: {str(count_Imp)}\n')

        else:
            print ('RESULT: UNSAT')
            out_file.write('Result: UNSAT \n')
        
        out_file.write(f'Execution Time: {str(exe_time)}\n')
        out_file.write(f'Memory: {str(memory_usage)}\n')
        out_file.close()