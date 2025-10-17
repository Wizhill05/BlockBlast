import ssmanager
import time
import numpy as np


def show(arr):
    if np.shape(arr) == (8, 8):
        print(arr)
    else:
        print("not 8x8")


def main():
    bounding_box = (1538, 355, 1892, 709)
    while True:
        array = ssmanager.board(bounding_box)
        show(array)
        time.sleep(0.5)


if __name__ == "__main__":
    main()
