import numpy as np
import ssmanager
import train_model
import recognition

# img = ssmanager.get_adb_screenshot()
# board = ssmanager.board(img)
# shapearr = ssmanager.shapes(img)
# shapes_recognized = train_model.predict_images((shapearr))

# for i in shapes_recognized:
#     print(np.array(recognition.Key[i]))
#     print()

# print(board)

board = np.array(
    [
        [0, 0, 0, 0, 1, 0, 1, 1],
        [0, 1, 1, 0, 1, 1, 1, 1],
        [0, 1, 0, 0, 1, 1, 0, 1],
        [1, 1, 0, 1, 1, 1, 0, 0],
        [1, 1, 0, 1, 1, 0, 1, 0],
        [0, 0, 1, 0, 0, 0, 0, 1],
        [0, 1, 1, 0, 1, 0, 0, 0],
    ]
)

shapearr = [
    np.array([[1, 0], [1, 1], [0, 1]]),
    np.array([[1, 1], [1, 0], [1, 0]]),
    np.array([[1, 1, 1], [1, 1, 1]]),
]


def try_to_fit(board: np.array, block: np.array):
    shape_board = board.shape
    shape_block = block.shape

    solutions = []

    for j in range(shape_board[0] - shape_block[0] + 1):
        for i in range(shape_board[1] - shape_block[1] + 1):
            # print(i, j)
            # print(board[i : i + shape_block[0], j : j + shape_block[1]])
            # print(block)
            # print(
            #     ((board[i : i + shape_block[0], j : j + shape_block[1]] + block).flatten())
            # )
            if (
                max(
                    (
                        board[j : j + shape_block[0], i : i + shape_block[1]] + block
                    ).flatten()
                )
                == 1
            ):
                solutions.append(i, j)

        return solutions
