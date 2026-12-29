"""The morning report of the primer: reads orders.csv, sorts out what is wrong, and says what each warehouse has to send."""
import csv
import sys


def problem(row):
    """What is wrong with this line? Nothing: None."""
    if not row["pieces"].isdigit() or int(row["pieces"]) == 0:
        return f"pieces is \"{row['pieces']}\""
    if row["warehouse"] == "":
        return "no warehouse"
    return None


def read_orders(path):
    good, bad = [], []
    with open(path, encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            wrong = problem(row)
            if wrong:
                bad.append((row["order"], wrong))
            else:
                good.append({**row, "pieces": int(row["pieces"]), "price": int(row["price"])})
    return good, bad


def totals(orders):
    """Rupees for each warehouse."""
    result = {}
    for order in orders:
        name = order["warehouse"]
        result[name] = result.get(name, 0) + order["pieces"] * order["price"]
    return result


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "orders.csv"
    try:
        good, bad = read_orders(path)
    except FileNotFoundError:
        print(f"I cannot find the file {path}")
        return 1
    print(f"{len(good)} good orders, {len(bad)} to look at")
    for name, rupees in sorted(totals(good).items(), key=lambda pair: -pair[1]):
        print(f"   {name:<10} {rupees:>7,} rupees")
    for number, wrong in bad:
        print(f"   order {number}: {wrong}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
