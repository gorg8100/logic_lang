from lang_process import *


def main():
    parser = Parser("connects.txt")
    schem = parser.parse()
    schem.debug_info()
    for i in range(5):
        print("=====================")
        schem.tact()
        schem.debug_info()
    return


if __name__ == "__main__":
    main()
