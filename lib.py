from collections import defaultdict
import sys, random

def get_counter(clauses):
    counter = {}
    for clause in clauses:
        for literal in clause:
            if literal in counter:
                counter[literal] += 1
            else:
                counter[literal] = 1
    return counter

def random_method(clauses):
    counter = get_counter(clauses)
    return random.choice(list(counter.keys()))


def JW_2_side_method(clauses):
  lit_wt = defaultdict(int)
  for clause in clauses:
    for literal in clause:
      lit_wt[abs(literal)] += 2 ** -len(clause)
  return max(lit_wt, key=lit_wt.get)


def all_vars_assigned(nvars ,M):        
    return True if len(M) >= nvars else False

def random_pick(nvars, M):
   opt = [x for x in range(-nvars,nvars+1) if x not in M and -x not in M and x!=0]
   return random.choice(opt)

def JW_2_sided_method_pick(clauses,nvars,M):
    opt = [x for x in range(-nvars,nvars+1) if x not in M and -x not in M and x!=0]
    lit_wt = defaultdict(int)
    for clause in clauses:
        for literal in clause:
            if literal in opt:
                lit_wt[abs(literal)] += 2 ** -len(clause)
    return max(lit_wt, key=lit_wt.get)


def Analyze_Conflict(M, conflict,decide_pos):   
    learn = []
    for x in decide_pos:
        learn.append(-M[x])
    return learn

def add_learned_clause_to(clauses,literal_watch,clauses_literal_watched,Learned_c,M):
    if len(Learned_c) == 0:
        return -1
    if len(Learned_c) == 1:             
        M.append(Learned_c[0])
        return 1,Learned_c[0]
    clauses.append(Learned_c)           
    A = Learned_c[0]
    B = Learned_c[1]
    i = len(clauses)-1
    newc = []
    newc.append(A)
    newc.append(B)
    clauses_literal_watched.append(newc)
    literal_watch[A].append(i)
    literal_watch[B].append(i)
    return 0

def Backjump(M, dec_level, decide_pos,Imp_count):         
    Imp_count = Imp_count + len(M) - len(decide_pos)
    if not decide_pos:
        return -1,-1,Imp_count
    dec_level = decide_pos.pop()
    literal = M[dec_level]
    del M[dec_level:]
    return 0,-literal,Imp_count


def check_status(clause,M,A,B):
    unit = 0
    if A in M or B in M:                   
        return "Satisied",M,A,B,unit
    sym=[]                                  
    for literal in clause:                  
        if -literal not in M:
            sym.append(literal)
        if literal in M :
            if -A not in M :
                return "Satisied",M,A,literal,unit
            return "Satisied",M,literal,B,unit
    if len(sym) == 1:                              
        return "Unit",M,A,B,sym[0]
    if len(sym) == 0:                              
        return "Unsatisfied",M,A,B,unit
    else :
        return "Unresolved",M,sym[0],sym[1],unit   

