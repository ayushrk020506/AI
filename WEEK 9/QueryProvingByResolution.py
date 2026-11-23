
import re
from itertools import count

# --------------------------------
# Parse FOL literals and clauses
# --------------------------------
print("Ayush R Kallingal\n1WN24CS057")
def parse_literal(text):
    text = text.strip()
    match = re.fullmatch(r'(~?)([A-Za-z_]\w*)\((.*)\)', text)

    if not match:
        raise ValueError("Invalid literal: " + text)

    negated, predicate, args = match.groups()

    arguments = [x.strip() for x in args.split(",")]
    if not args.strip():
        arguments = []

    return (not bool(negated), predicate, tuple(arguments))


def parse_clause(text):
    return tuple(parse_literal(x) for x in text.split("|"))


def display_literal(lit):
    positive, predicate, args = lit
    prefix = "" if positive else "~"
    return prefix + predicate + "(" + ",".join(args) + ")"


def display_clause(clause):
    if not clause:
        return "□"
    return " | ".join(display_literal(x) for x in clause)


# --------------------------------
# Variable identification
# --------------------------------

def is_variable(term):
    return term[0].isupper()


# --------------------------------
# Apply substitutions
# --------------------------------

def substitute(term, subst):
    while term in subst:
        term = subst[term]
    return term


def apply_substitution(literal, subst):
    sign, predicate, args = literal

    new_args = tuple(substitute(arg, subst) for arg in args)

    return (sign, predicate, new_args)


# --------------------------------
# Unification algorithm
# --------------------------------

def unify_terms(a, b, subst):

    a = substitute(a, subst)
    b = substitute(b, subst)

    if a == b:
        return True

    if is_variable(a):
        subst[a] = b
        return True

    if is_variable(b):
        subst[b] = a
        return True

    return False


def unify_literals(lit1, lit2):

    sign1, pred1, args1 = lit1
    sign2, pred2, args2 = lit2

    if sign1 == sign2:
        return None

    if pred1 != pred2 or len(args1) != len(args2):
        return None

    subst = {}

    for a, b in zip(args1, args2):
        if not unify_terms(a, b, subst):
            return None

    return subst


# --------------------------------
# Rename variables to avoid clashes
# --------------------------------

variable_counter = count()

def standardize_apart(clause):

    mapping = {}
    prefix = "V" + str(next(variable_counter)) + "_"

    new_clause = []

    for sign, pred, args in clause:

        new_args = []

        for arg in args:

            if is_variable(arg):

                if arg not in mapping:
                    mapping[arg] = prefix + arg

                new_args.append(mapping[arg])

            else:
                new_args.append(arg)

        new_clause.append((sign, pred, tuple(new_args)))

    return tuple(new_clause)


# --------------------------------
# Remove duplicate literals
# --------------------------------

def simplify_clause(clause):

    result = []

    for literal in clause:
        if literal not in result:
            result.append(literal)

    # Remove tautological clauses
    for lit in result:
        opposite = (not lit[0], lit[1], lit[2])

        if opposite in result:
            return None

    return tuple(result)


# --------------------------------
# Resolution algorithm
# --------------------------------

def resolve(c1, c2):

    c1 = standardize_apart(c1)
    c2 = standardize_apart(c2)

    resolvents = []

    for i, lit1 in enumerate(c1):

        for j, lit2 in enumerate(c2):

            subst = unify_literals(lit1, lit2)

            if subst is not None:

                remaining = (
                    list(c1[:i]) + list(c1[i+1:]) +
                    list(c2[:j]) + list(c2[j+1:])
                )

                new_clause = tuple(
                    apply_substitution(lit, subst)
                    for lit in remaining
                )

                new_clause = simplify_clause(new_clause)

                if new_clause is not None:
                    resolvents.append(new_clause)

    return resolvents


# --------------------------------
# Main resolution prover
# --------------------------------

def prove(kb, query):

    clauses = [parse_clause(x) for x in kb]

    # Negate the query
    negated_query = parse_literal("~" + query)
    clauses.append((negated_query,))

    print("\nInitial Knowledge Base:")
    for i, clause in enumerate(clauses):
        print(f"C{i+1}: {display_clause(clause)}")

    print("\nStarting Resolution...\n")

    seen = {tuple([display_clause(c)]) for c in clauses}
    step = 1

    while step <= 1000:

        new_clauses = []

        for i in range(len(clauses)):

            for j in range(i + 1, len(clauses)):

                resolvents = resolve(clauses[i], clauses[j])

                for new_clause in resolvents:

                    if not new_clause:
                        print(f"Step {step}:")
                        print("Resolved clauses:")
                        print(f"  {display_clause(clauses[i])}")
                        print(f"  {display_clause(clauses[j])}")
                        print("  Result: □")
                        print("\nSUCCESS: Query is PROVED!")
                        return True

                    key = tuple([display_clause(new_clause)])

                    if key not in seen:

                        seen.add(key)
                        new_clauses.append(new_clause)

                        print(f"Step {step}:")
                        print(f"  {display_clause(clauses[i])}")
                        print(f"  {display_clause(clauses[j])}")
                        print(f"  => {display_clause(new_clause)}\n")

                        step += 1

                        if step > 1000:
                            break

                if step > 1000:
                    break

            if step > 1000:
                break

        if not new_clauses:
            print("\nFAILURE: No contradiction found.")
            print("Query could not be proved.")
            return False

        clauses.extend(new_clauses)

    print("\nResolution limit reached.")
    print("Could not determine whether the query is provable.")
    return False


# --------------------------------
# User Input
# --------------------------------

print("FIRST ORDER LOGIC - RESOLUTION THEOREM PROVER")

print("\nEnter Knowledge Base clauses in CNF.")
print("Enter one clause per line.")
print("Use | for OR and ~ for NOT.")
print("Use uppercase variable names and lowercase constants.")
print("Press ENTER on an empty line to finish.\n")

kb = []

while True:
    clause = input("KB: ").strip()

    if clause == "":
        break

    kb.append(clause)

query = input("\nEnter the query to prove: ").strip()

prove(kb, query)
