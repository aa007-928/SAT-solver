# read CNF file

def read_file(fileName):
    clauses = []
    for line in open(fileName):
        if line[0] != 'c':
          if line[0] == '%':
             break
          if line[0] == 'p':
            nvars, nclauses = line.split()[2:4]
          else:
            clause = [int(x) for x in line[:-2].split()]
            clauses.append(clause)
    return clauses, int(nvars)

#clauses, nvars = read_file(fileName)