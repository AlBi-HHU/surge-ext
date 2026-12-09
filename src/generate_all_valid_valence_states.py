elements = {
    "H":  {"valence_e": 1, "period": 1, "organic": True},
    "B":  {"valence_e": 3, "period": 2, "organic": False},
    "C":  {"valence_e": 4, "period": 2, "organic": True},
    "N":  {"valence_e": 5, "period": 2, "organic": True},
    "O":  {"valence_e": 6, "period": 2, "organic": True},
    "F":  {"valence_e": 7, "period": 2, "organic": False},
    "Al": {"valence_e": 3, "period": 3, "organic": False},
    "Si": {"valence_e": 4, "period": 3, "organic": False},
    "P":  {"valence_e": 5, "period": 3, "organic": True},
    "S":  {"valence_e": 6, "period": 3, "organic": True},
    "Cl": {"valence_e": 7, "period": 3, "organic": False},
}


# Calculate formal charge
def formal_charge(elem, bond_order_sum, lp):
    return elements[elem]["valence_e"] - (bond_order_sum + 2 * lp)


combinations_list = []

for elem in ["H", "B", "C", "N", "O", "F", "Al", "Si", "P", "S", "Cl"]:

    p = elements[elem]["period"]

    if p == 1:
        bond_values = [1]
        lp_values = [0]

    elif p == 2:
        # Second period: maximum octet
        bond_values = range(1, 5)
        lp_values = range(0, 5)

    elif p == 3:
        # Third period: allow hypervalency
        bond_values = range(1, elements[elem]["valence_e"] + 1)
        lp_values = range(0, 4)

    else:
        continue

    for bos in bond_values:
        for lp in lp_values:

            # Second period: no more than octet
            if p == 2 and (bos + lp) > 4:
                continue

            # Second period: at least octet,
            # except B, which may have a sextet
            if p == 2 and (bos + lp) < 4:
                if not (elem == "B" and (bos + lp) == 3):
                    continue

            # Third period: octet is the lower limit
            # except Al, which may have a sextet
            if p == 3 and (bos + lp) < 4:
                if not (elem == "Al" and (bos + lp) == 3):
                    continue

            ch = formal_charge(elem, bos, lp)

            # Exclude O with +2 charge
            if elem == "O" and ch == 2:
                continue

            # Exclude combinations exceeding valence electrons
            if bos + lp > elements[elem]["valence_e"]:
                continue

            combinations_list.append(
                {
                    "element": elem,
                    "bond_order_sum": bos,
                    "lone_pairs": lp,
                    "formal_charge": ch,
                }
            )

def standard_valence(elem):
    period = elements[elem]["period"]
    valence_e = elements[elem]["valence_e"]

    if period == 1:
        max_electrons = 2
    elif elem in {"B", "Al"}:
        max_electrons = 6
    else:
        max_electrons = 8

    return max_electrons - valence_e

output = []

# Preserve element order from combinations_list
element_order = list(dict.fromkeys(
    item["element"] for item in combinations_list
))

counter = 1

for elem in element_order:

    organic = str(elements[elem]["organic"]).lower()
    standard = standard_valence(elem)

    # Get all combinations for this element
    entries = [
        item for item in combinations_list
        if item["element"] == elem
    ]

    # Put standard neutral configuration first
    entries.sort(
        key=lambda item: (
            not (
                item["bond_order_sum"] == standard
                and item["formal_charge"] == 0
            )
        )
    )

    for item in entries:

        bos = item["bond_order_sum"]
        charge = item["formal_charge"]

        # Charge sign: 0 = neutral, 1 = negative, 2 = positive
        sign = 0 if charge == 0 else (1 if  charge < 0 else 2)

        if bos == standard and charge == 0:
            name = elem
        else:
            name = f"{elem}({bos}.{sign}.{abs(charge)})"

        line = (
            f'{{"{name}", "{elem}", {organic}, '
            f'{bos}, 0, {bos}, {counter}, {charge}}},'
        )

        output.append(line)
        counter += 1

for line in output:
    print(line)

print("{ NULL, NULL, false, 0, 0, 0, 0, 0}")
