def main():
    print("ok")
    return

def echo(x):
    print(x)
    return

def add(vals):
    a = vals.get("a", 0)
    b = vals.get("b", 0)

    print(a + b)
    return a + b

if __name__ == "__main__":
    main()