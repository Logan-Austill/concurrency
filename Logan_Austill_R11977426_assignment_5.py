from multiprocessing import Pool
import argparse
import os

# global variable declarations of sets to search through
fibNumbers = {0, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89}
primeNumbers = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89}
powOfTwo = {1, 2, 4, 8, 16, 32, 64}

# empty global variable to store read only matrix locally within functions
global_matrix = None

# propagation loop for conversion logic
# remains largely unchanged from the serial version of the project
def propagation_loop(args):
    # m = reference matrix, row_start = beginning of row chunk, row_end = end of row chunk, rows = rows in m
    # cols = columns in m
    m, row_start, row_end, rows, cols = args

    # pulling in blank global_matrix and creating local reference to m
    global global_matrix
    m_local = m

    # creating local references to rows and columns
    rows_local = rows
    cols_local = cols

    # list used to hold updated values by row to be later appended to partial_row
    partial_row = []

    # setting bounds for inner and outer score summations
    inner_bounds = [(i, j) for i in range(-1, 2) for j in range(-1, 2) if not (i == 0 and j == 0)]
    outer_bounds = [(i, j) for i in range(-2, 3) for j in range(-2, 3) if abs(i) > 1 or abs(j) > 1]

    # iterating through row chunk
    for r in range(row_start, row_end):
        # creating list to hold new row values
        new_row = []
        # iterating through cols of row chunk
        for c in range(cols_local):
            # clearing score values
            inner_score = outer_score = influence_score = 0

            # calculating innerScore within the required radius
            for i, j in inner_bounds:
                # setting innerScore offset
                iRow = r + i
                jCol = c + j

                # summing up cell values in the inner ring
                if 0 <= iRow < rows_local and 0 <= jCol < cols_local:
                    m_i = m_local[iRow]     # i think i could place this before the if statement idk
                    inner_score += m_i[jCol]

            # calculating outerScore within the required radius
            for i, j in outer_bounds:
                # setting outerScore offset
                iRow = r + i
                jCol = c + j

                # summing up cell values in the outer ring
                if 0 <= iRow < rows_local and 0 <= jCol < cols_local:
                    m_i = m_local[iRow]
                    outer_score += m_i[jCol]

            # calculating influenceScore
            influence_score = (inner_score * 2) + outer_score

            # local variable to store newly calculated element value
            # local variable to store current row
            # local variable to store old element value
            new_value = 0
            row = m_local[r]
            old_value = row[c]

            # propagation update logic, using sets to search through instead of calculating each check
            if old_value == 3:
                if influence_score in powOfTwo:
                    new_value = 0
                elif outer_score < 2:
                    new_value = 1
                else:
                    new_value = old_value
            elif old_value == 1:
                if inner_score in fibNumbers:
                    new_value = 3
                elif influence_score <= 0:
                    new_value = 0
                else:
                    new_value = old_value
            elif old_value == 0:
                if influence_score in primeNumbers:
                    new_value = 1
                elif influence_score < 0 and abs(influence_score) in primeNumbers:
                    new_value = -1
                else:
                    new_value = old_value
            elif old_value == -1:
                if inner_score < 0 and abs(inner_score) in fibNumbers:
                    new_value = -3
                elif influence_score >= 0:
                    new_value = 0
                else:
                    new_value = old_value
            elif old_value == -3:
                if influence_score < 0 and abs(influence_score) in powOfTwo:
                    new_value = 0
                elif outer_score > -2:
                    new_value = -1
                else:
                    new_value = old_value

            # hopefully catching any errors
            else:
                print("Propagation Error")

            # append new_value to new_row
            new_row.append(new_value)
        # appending tuple to partial_row consisting of (r = row number, new_row = list of new_values)
        partial_row.append((r, new_row))

    return partial_row

# function to calculate chunks based on rows and number of processes
# i could've done this inside propagation_parallel but i felt the overhead wasn't too expensive
def row_chunks(rows, num_processes):
    # floor division to divide rows evenly by number of processes
    # remainder to collect uneven distribution
    base = rows // num_processes
    remainder = rows % num_processes

    # chunk list to store row chunks
    # start to mark the beginning of a new chunk
    chunks = []
    start = 0

    # distributing row chunks for each process
    for i in range(num_processes):
        # adding remainder rows to earlier chunks
        # marking the end of the chunk
        extra = 1 if i < remainder else 0
        end = start + base + extra

        # adding row chunk to chunks list
        # updating the beginning of a new chunk
        chunks.append((start, end))
        start = end

    # returning list of chunks
    return chunks

# starting the concurrent execution of propagation_loop
def propagation_parallel(matrix, pool, num_processes):
    # creating local references to rows and columns
    rows = len(matrix)
    cols = len(matrix[0])

    # grabbing blank global_matrix and using it to set a local reference to matrix
    global global_matrix
    global_matrix = matrix

    # calling row_chunks to get a list of row chunks based on number of processes
    chunks = row_chunks(rows, num_processes)

    # establishing args for processes to be passed to propagation_loop
    args = [(matrix, start, end, rows, cols) for start, end in chunks]

    # calling for results from propagation_loop for however many processes
    results = pool.map(propagation_loop, args)  # important to pass chunk sections for each process

    # creating a blank matrix of the correct dimensions to populate with results
    new_matrix = [None] * rows

    # populating new_matrix with results from propagation_loop
    for partial in results:
        # using r as a reference to which row the row_data belongs to
        for r, row_data in partial:
            # populating new_matrix at row r with the new row_data
            new_matrix[r] = row_data

    # returning updated matrix
    return new_matrix

def main():
    # sets to be used for string to value and vice versa conversion
    char_values = {"O" : 3,
                  "o" : 1,
                  "." : 0,
                  "x" : -1,
                  "X" : -3}
    
    string_values = {3 : "O",
                    1 : "o",
                    0 : ".",
                    -1 : "x",
                    -3 : "X"}

    # set of valid symbols expected in input matrix
    valid_symbols = {"O", "o", ".", "x", "X"}

    parser = argparse.ArgumentParser(description="Used to handle input/output files")

    # command line argument handling
    parser.add_argument("-i", "--input", required=True, help="Input file path")
    parser.add_argument("-o", "--output", required=True, help="Output file path")
    parser.add_argument("-p", "--numProcesses", required=False, type=int, help="Number of processes to use")

    # using args variable to reference parsed arguments from command line
    args = parser.parse_args()

    # establishing input, output files and number of processes requested
    input_file = args.input
    output_file = args.output
    num_processes = args.numProcesses

    # detecting if there was no number of processes argument found
    if num_processes is None:
        num_processes = 1

    # print input/output files to console
    print(f"Input file: {input_file}")
    print(f"Output file: {output_file}")

    # checking if input file was found
    if not os.path.exists(args.input):
        print("No input file found")
        exit(1)

    # using "with" to handle opening and closing files
    with open(input_file, "r") as inFile, open(output_file, "w") as outFile:

        # creating a nested list version of the input matrix
        input_matrix = [list(line.strip()) for line in inFile if line.strip()]

        # grabbing dimensions of input matrix
        rows = len(input_matrix)
        cols = len(input_matrix[0])

        # checking to see if an invalid character is found
        for r in range(rows):
            for c in range(cols):
                if input_matrix[r][c] in valid_symbols:
                    continue
                else:
                    print("Invalid symbol found")
                    exit(2)
        
        # checking if all subsequent rows match the first rows length
        if not all(len(row) == cols for row in input_matrix):
            print("Jagged matrices are not allowed")
            exit(3)

        # matrix used to hold numerical values of input matrix
        numerical_matrix = [[0 for _ in range(cols)] for _ in range(rows)]

        # populating numericalMatrix with integer values of their respected characters
        for r in range(rows):
            for c in range(cols):
                numerical_matrix[r][c] = char_values[input_matrix[r][c]]

        # using pool to avoid processes creation overhead for each iteration of loop
        with Pool(processes=num_processes) as pool:
            # main loop to process input matrix
            for step in range(100):
                numerical_matrix = propagation_parallel(numerical_matrix, pool, num_processes)

        # converting ints back to strings row by row and writing to output file
        for r in range(rows):
            # Convert the row of ints to a list of characters
            output_row = [string_values[cell] for cell in numerical_matrix[r]]
            outFile.write("".join(output_row) + "\n")

if __name__ == "__main__":
    main()
            
