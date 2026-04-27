import math
import argparse
import os

def main():
    # sets to be used for string to value and vice versa conversion
    charValues = {"O" : 3,
                  "o" : 1,
                  "." : 0,
                  "x" : -1,
                  "X" : -3}
    
    stringValues = {3 : "O",
                    1 : "o",
                    0 : ".",
                    -1 : "x",
                    -3 : "X"}

    validSymbols = {"O", "o", ".", "x", "X"}

    # sets to search through rather than calculate
    fibNumbers = {0, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89}
    primeNumbers = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89}
    powOfTwo = {1, 2, 4, 8, 16, 32, 64}

    parser = argparse.ArgumentParser(description="Used to handle input/output files")

    # command line argument handling
    parser.add_argument("-i", "--input", required=True, help="Input file path")
    parser.add_argument("-o", "--output", required=True, help="Output file path")

    # separating input from output
    args = parser.parse_args()
    input_file = args.input
    output_file = args.output

    # print input/output files to console
    print(f"Input file: {input_file}")
    print(f"Output file: {output_file}")

    # checking if input file was found
    if not os.path.exists(args.input):
        print("No input file found")
        exit(1)

    # Using "with" to handle opening and closing files
    with open(input_file, "r") as inFile, open(output_file, "w") as outFile:

        # creating a nested list version of the input matrix
        inputMatrix = [list(line.strip()) for line in inFile if line.strip()]

        # grabbing dimensions
        rows = len(inputMatrix)
        cols = len(inputMatrix[0])

        # checking to see if an invalid character is found
        for r in range(rows):
            for c in range(cols):
                if inputMatrix[r][c] in validSymbols:
                    continue
                else:
                    print("Invalid symbol found")
                    exit(2)

        # grabbing length of the first row in inputMatrix
        firstRowLength = len(inputMatrix[0])
        
        # checking if all subsequent rows match the first rows length
        if not all(len(row) == firstRowLength for row in inputMatrix):
            print("Jagged matrices are not allowed")
            exit(3)

        # matrix used to hold numerical values of input matrix
        numericalMatrix = [[0 for _ in range(cols)] for _ in range(rows)]

        # populating numericalMatrix with integer values of their respected characters
        for r in range(rows):
            for c in range(cols):
                numericalMatrix[r][c] = charValues[inputMatrix[r][c]]
        
        # propagation loop for conversion logic
        def propagation_loop(m):
            # matrix used to hold updated values
            newMatrix = [[0 for _ in range(cols)] for _ in range(rows)]
            
            # main loop
            for r in range(rows):
                for c in range(cols):

                    # clearing score values
                    innerScore = outerScore = influenceScore = 0

                    # calculating innerScore within the required radius
                    for i in range(-1, 2):
                        for j in range(-1, 2):
                            
                            # setting innerScore offset
                            iRow = r + i
                            jCol = c + j

                            # skipping the center cell
                            if i == 0 and j == 0:
                                continue

                            # boundary checking and adding values
                            elif 0 <= iRow < rows and 0 <= jCol < cols:
                                innerScore += m[iRow][jCol]

                    # calculating outerScore within the required radius
                    for i in range(-2, 3):
                        for j in range(-2, 3):

                            # setting outerScore offset
                            iRow = r + i
                            jCol = c + j

                            # skipping everything within the outer radius
                            if abs(i) <= 1 and abs(j) <= 1:
                                continue

                            # checking bounds and adding values
                            elif 0 <= iRow < rows and 0 <= jCol < cols:
                                outerScore += m[iRow][jCol]

                    # calculating influenceScore
                    influenceScore = (innerScore * 2) + outerScore
                    
                    # propagation update logic, using sets to search through
                    # instead of calculating each check
                    if m[r][c] == 3:
                        if influenceScore in powOfTwo:
                            newMatrix[r][c] = 0
                        elif outerScore < 2:
                            newMatrix[r][c] = 1
                        else:
                            newMatrix[r][c] = m[r][c]
                    elif m[r][c] == 1:
                        if innerScore in fibNumbers:
                            newMatrix[r][c] = 3
                        elif influenceScore <= 0:
                            newMatrix[r][c] = 0
                        else:
                            newMatrix[r][c] = m[r][c]
                    elif m[r][c] == 0:
                        if influenceScore in primeNumbers:
                            newMatrix[r][c] = 1
                        elif influenceScore < 0 and abs(influenceScore) in primeNumbers:
                            newMatrix[r][c] = -1
                        else:
                            newMatrix[r][c] = m[r][c]
                    elif m[r][c] == -1:
                        if innerScore < 0 and abs(innerScore) in fibNumbers:
                            newMatrix[r][c] = -3
                        elif influenceScore >= 0:
                            newMatrix[r][c] = 0
                        else:
                            newMatrix[r][c] = m[r][c]
                    elif m[r][c] == -3:
                        if influenceScore < 0 and abs(influenceScore) in powOfTwo:
                            newMatrix[r][c] = 0
                        elif outerScore > -2:
                            newMatrix[r][c] = -1
                        else:
                            newMatrix[r][c] = m[r][c]

                    # hopefully catching any erros
                    else:
                        print("Propagation Error")

            # returning the updated matrix
            return (newMatrix)

        # loop to call propagation_loop() function that feeds the updated numericalMatrix back into the function call
        loop = 100
        for step in range(loop):
            numericalMatrix = propagation_loop(numericalMatrix)

        # converting ints back to strings row by row and writing to output file
        for r in range(rows):
            
            # Convert the row of ints to a list of characters
            output_row = [stringValues[cell] for cell in numericalMatrix[r]]
            outFile.write("".join(output_row) + "\n")

if __name__ == "__main__":
    main()
            
