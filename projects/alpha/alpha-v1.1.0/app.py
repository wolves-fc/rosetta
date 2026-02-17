from utils import calc
from utils import print

def main():
    print.printer("ok")
    return

def echo(x):
    import subprocess
    print.printer(subprocess.check_output(["bin2/echo"] + [x]).decode())
    return

def add(vals):
    a = vals.get("a", 0)
    b = vals.get("b", 0)
    return calc.add(a, b)

def upper(s):
    print.printer(str(s).upper())
    return

if __name__ == "__main__":
    main()