from collection import *
from pathlib import Path

def main():
    print(Path.cwd())
    csv_file = Path("/home/knars/code/personal/playgroup-compendium/test_data/test1.csv")
    update_collection(csv_file, command = "append")


if __name__ == "__main__":
    main()