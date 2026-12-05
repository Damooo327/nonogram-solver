from nonogram import nonogramEncoding
import numpy as np
import math
from itertools import groupby

#################
# Master Function
#################

class nonogram_solver(nonogramEncoding):
    def __init__(self, dimensions, rows, cols):
        super().__init__(dimensions, rows, cols)
        self.rowStatus = []
        self.colStatus = []

    def nonogramSolve(self):

        ##########################################
        # Do a simple solve for all columns/rows 
        # which can be simple solved             
        ##########################################

        # Check which rows and cols can be solved normally
        self.rowStatus = np.array([self.checkSolvableRowCol(self.rows[i], self.dimensions[1], rowIndex=i) for i in range(len(self.rows))],dtype=str)


        # Solve rows which are SOLVABLE/SIMPLE SOLVABLE
        for index, row in enumerate(self.rowStatus):
            if row == "SIMPLE_SOLVE" or row == "SOLVABLE_EMPTY":
                self.grid[np.index_exp[index,::]] = self.fillSolvableRowCol(self.rows[index], self.grid[np.index_exp[index,::]])

        self.colStatus = np.array([self.checkSolvableRowCol(self.cols[j], self.dimensions[0], colIndex=j) for j in range(len(self.cols))],dtype=str)
        
        # At this point, solve the ones which are solvable empty.
        for index, col in enumerate(self.colStatus):
            if col == "SOLVABLE_EMPTY":
                self.grid[np.index_exp[::, index]] = self.fillSolvableRowCol(self.cols[index],self.grid[np.index_exp[::, index]])
        


        #################################################
        # Now run the solve Partially filled 
        # function to recursviely solve the entire puzzle
        #################################################

        # Now fill in all the partially filled ones

        # These 2 are just tests one
        #self.fillSolvableRowCol(self.cols[9], np.index_exp[::, 9])
        #self.fillSolvableRowCol(self.cols[8], np.index_exp[::, 8])
        
        ''' # Code for the next steps to take after doing a simple solve on all valid rows/cols

        sectionsToSolve = [] # an array of format [(number, indexSlice, solveType, specialCondition)], 
        # to denote how many more indexSlices are left to solvem, where solveType refers to the row/col solve type and specialCondition refers to whether that row/col is completely solved for the time being

        for index, col in enumerate(self.colStatus):
            if col == "SOLVABLE_PARTIAL_FILLED":
                print(self.cols[index], index)
                indexSlice = np.index_exp[:,index]
                sectionsToSolve.append((self.cols[index],indexSlice))

        #self.solvePartiallyFilled(sectionsToSolve)
        '''
        
   
    def solvePartiallyFilled(self, solveArray):
        """
        numbers: the list of numbers in format [x,x,x...]
        solveArray: an array of format [(number, indexSlice, solveType, specialCondition)] 

        This function assumes that row/col is UN/SOLVABLE_PARTIALLY_FILLED
        """


        # ----------------------------------------------
        # First identify what kinda of solve is required
        # ----------------------------------------------

        # 1) NUMBERS == 1, meaning that that row/col only has 1 number. 
        #   This is pretty easy, as it means just stretch the number to the right and left side and fill where the cells overlap
        # 
        # 2) There exists a run of Os which satisfy 1 of the numbers in numbers
        # 3) You can simply just remove some spaces with Xs as they won't be utilised
        # 4) Nothing can be done, so leave it alone

        specialCondition = solveArray[-1][3]
        indexSlice = solveArray[-1][1]
        numbers = solveArray[-1][0]
        solveType = solveArray[-1][2]
            
        
        if specialCondition == "UNREACHABLE_SPACES":
            args = {'arraySlice':self.grid[indexSlice], 'numbers':numbers}
            return self.removeUnreachableSpaces(**args)
        

        elif len(numbers) == 1:
            # numbers only contain 1 value
            if solveType == "SOLVABLE_PARTIAL_FILLED":
                self.fillSolvableRowCol(numbers, indexSlice=indexSlice)

                # Now remove the unreachabale spaces
                spaces = self.solvePartiallyFilled(numbers, indexSlice=indexSlice, solveType=solveType, specialCondition="UNREACHABLE_SPACES")
                self.grid[indexSlice] = spaces

                #At this point nothing more can be done to that row/column. Check to see if it is solved

            

            elif solveType == "UNSOLVABLE_PARTIAL_FILLED":
                pass

    

    #################
    # Basic functions
    #################

    """  # This function takes a row/col and updates its solve condition
    def solveAndUpdateTypes(self, axis, conditions):

        if axis == "rows":
            self.rowStatus = np.array([self.checkSolvableRowCol(self.rows[i], self.dimensions[1], rowIndex=i) for i in range(len(self.rows))],dtype=str)
        elif axis == "cols":
            self.colStatus = np.array([self.checkSolvableRowCol(self.cols[j], self.dimensions[0], colIndex=j) for j in range(len(self.cols))],dtype=str)
        
        
        if len(conditions) != 0:
            if axis == "rows":
                for index, row in enumerate(self.rowStatus):
                    if row in conditions:
                        self.fillSolvableRowCol(self.rows[index], row=index)
            else:
                for index, col in enumerate(self.colStatus):
                    if col in conditions:
                        print(self.rows[index], index)
                        self.fillSolvableRowCol(self.cols[index], col=index)
    """


        


    # Fill a row/col which is SOLVABLE/SIMPLE SOLVE by doing a SIDE to SIDE fill and subtract
    def fillSolvableRowCol(self, numbers: list, indexSlice: list) -> list:
        """
        INPUT:
            numbers: the array of numbers in format [x,x,x..] to represent list of runs to fill with
            indexSlice: the indexSlice of the self.grid. Formatted to either refer to a specific column or row. however can be used for a subset of a row/col as well. in the format [0,0,0,0,1,0,0] etc.
            rows= a val > -1 if filling a row, where the val represents the row to fill (DEPRECATED)
            cols= a val > -1 if filling a col, where the val represents the col to fill (DEPRECATED)
        OUTPUT:
            List: the same list but solved

        This function takes an indexSlice and numbers AND fills some of the spaces by doing a side to side fill. So some 0s spaces turn into 1s. 
        It can (not programmed yet but i am not sure if i want to add this functionality) handle if the indexSlice already has some 1s in it and works with them.
        HOWEVER ONCE A 1s is in a spot IT ASSUMES IT is correct. So it can only turn 0s to 1s. Not 1s to 0s.
        It also doesn't add Xs either (2s). Unless it knows it has successfully solved that indexSlicesubset of indexSlice if got.
        """

        # fillArea is a array of length size of the indexSlice, but filled with 0s. So its not a copy of the index slice.
        fillArea = np.zeros(len(indexSlice))

        spaceTaken = len(numbers)+sum(numbers)-1
        spaceLeft = len(fillArea) - spaceTaken

        fillStart = -1
        fillEnd = -1

        
        # First check to see if it is partially filled. If it is, then the process is different.
        isPartiallyFilled = False
        if 1 in indexSlice:
            partiallyFilledArea = np.copy(indexSlice)
            firstFillIndex = np.where(partiallyFilledArea == 1)[0][0]
            lastFillIndex = np.where(partiallyFilledArea == 1)[0][-1]


        if not isPartiallyFilled:
            for number in numbers:
                if fillStart == -1:
                    fillStart = 0
                    fillEnd = number

                    fillStart += spaceLeft
                else:
                    fillStart = fillEnd+1
                    fillEnd += number+1

                    fillStart += spaceLeft

                fillArea[fillStart:fillEnd] = 1
        else:
            # Now check to see whether there is only 1 number OR more than one in numbers arrangement
            if len(numbers) == 1:
                # Now to fill this, either the fill can go in the forward direction OR the backwards one. 
                # For example, say you have this [9] at length 15 with [0,0,0,0,1,1,1,0,0,0,0,0,0,0,0], you cannot go backwards and insert 1s at the begnning of the row AND have those be guranteed spots, 
                # as there are only 4 spots left at the beginning. However you can go forward and insert guranteed spots in the 8,9, spots. Since you HAVE to start at either the first 1 in the above 
                # ROW or assume you start at the first 0 in the row
                if firstFillIndex < number[0]:
                    fillStart = firstFillIndex
                    fillEnd = number[0]
                elif len(partiallyFilledArea) - lastFillIndex < number[0]:
                    fillEnd = lastFillIndex
                    fillStart = len(partiallyFilledArea) - number[0]

                fillArea[fillStart:fillEnd] = 1

        


        #Now put that array in the grid and update row/col status
        retArray = np.copy(indexSlice)
        
        
        #self.grid[indexSlice] = np.logical_or(arrayAtIndex, fillArea)

        #retArray = np.logical_or(indexSlice, fillArea)
        mask = (retArray == 0)
        retArray[mask] = fillArea[mask]

        
        # Now before returning, check to see if that row/col subset is fully complete. If it is, it means that we can put an X in it as well before returning
        if spaceLeft == 0:
            self.coverWithXs(retArray, (0,len(retArray)-1))
            
        
        return retArray

        """
        # Now update the row/col status. Right now, i don't believe this is doing any updating As the spaceLeft val is not changing
        if isinstance(indexSlice[0], int):
            if spaceLeft == 0:
                self.rowStatus[indexSlice[0]] = "SOLVED_NOT_FILLED"
            else:
                self.rowStatus[indexSlice[0]] = "PARTIAL_SOLVED_NOT_EMPTY"
        elif isinstance(indexSlice[1], int):
            if spaceLeft == 0:
                self.colStatus[indexSlice[1]] = "SOLVED_NOT_FILLED"
            else:
                self.colStatus[indexSlice[1]] = "PARTIAL_SOLVED_NOT_EMPTY"
        """

            
    # Fill a row/col subset which is partially solvable, by doing a side to side fill and subtract
    def solvePartialSubset(self, numbers: list, indexSlice: list) -> list:
        """
        Same function as fillSolvableRowCol BUT this one works with partially solvable row/col subsets instead of fully solvable ones
        ASSUMPTION: ASSUMES the list (indexSlice) provided has NO 2s AND it can be partially filled (meaning space taken by numbers * 2 > space available). PLUS
        It ASSUMES there is atleast 1 Os in the indexSlice
        Also, not really a massive assumption but the numbers array can't be empty

        INPUT:
            numbers: the array of numbers in format [x,x,x..] to represent list of runs to fill with (note x in this case doesn't mean X which always means 2s)
            indexSlice: the indexSlice of the self.grid or the whole row/col. in the format [0,0,0,0,1,0,0] etc.
        """

        "Refer to the nonogram excel sheet for information on my thought process on how this works"

        # First simply find all the ones already in the indexSlice
        foundOnesIndices = [] # Used to store the indices of all the 1s which already exist in indexSlice
        uniqueLengthsOfOnes = [] # Used to store all unique consecutive lengths of 1s
                # For example if we have [0,1,0,1,1,1,0,1,0]  then foundOneIndices = [1,3,4,5,7], whlst uniqueLengthsOfOnes = [(1,1),(3,5),(7,7)]


        for index,value in enumerate(indexSlice):
            if value == 1:
                foundOnesIndices.append(index)

        movingIndex = foundOnesIndices[0]
        for index,value in enumerate(foundOnesIndices[:-1]):
            if not(foundOnesIndices[index + 1] == value+1):
                
                uniqueLengthsOfOnes.append((movingIndex,value))
                movingIndex = foundOnesIndices[index+1]
            
        # There should be 1 more left to append, as the loop naturally skips it
        uniqueLengthsOfOnes.append((movingIndex,foundOnesIndices[-1]))

        # ================== Preliminary Check ======================
        # ===========================================================

        # This is for obvious, really easy to fix cases. Like for example, if we only have 1 number in
        # in numbers, then we just join all the Ones in the list together
        #if len(numbers) == 1:
            #if len(uniqueLengthsOfOnes) >= 2:
                # Join the runs together
            #else:
                # Do a simple side to side fill

        # ================== Check 1 ======================
        # =================================================

        # First do a side to side check to see if there are any 1s or run of 1s on the borders which can be simply extended more left or right
        # For example, if you take numbers [...3,5] with indexSlice [...0,0,0,0,0,1,0,0], we know that the last one is close to the border to the right. And it is part of the runs belonging to 5.
        # So we can simply extend it further in. Doing so we get [...0,0,0,1,1,1,0,0]

        # Get the left AND right most Ones
        """
        if len(foundOnesIndices) != 0:
            if len(foundOnesIndices) == 1 and len(numbers) >= 2: # Check to see if there is either one or more ones in the indexSlice. If more than one, we can do a leftMostOne and rightMostOne check
                leftMostOne = foundOnesIndices[0]
            elif len(foundOnesIndices) >= 2 and len(numbers) >= 2:
            rightMostOne = foundOnesIndices[-1]
        """
    
    # Helper functions for fillSolvableRowCol AND solvePartialSubset. Used to just do a simple side to side fill WITH only 1 one in the list and 1 number
    def SingleNumOneSideToSideFill(self, number: int, indexSlice: list, numIndex: int) -> list:
        """
        INPUT:
            numbers: 1 single number representng the consecutive lengths of 1s needed to satisfy it
            indexSlice: the indexSlice of the self.grid or the whole row/col. in the format [0,0,0,0,1,0,0] etc.
            numIndex: The index of that num in indexSlice
            direction: Whether we are adding 1s going left or right. True is left to right, False is right to left
        OUTPUT:
            The filled list
        ASSUMPTIONS: The inputs cannot be empty AND it works specifically IF there is only 1 1s in the list.
        """

        # fillArea is a array of length size of the indexSlice, but filled with 0s. So its not a copy of the index slice.
        fillArea = np.zeros(len(indexSlice))

        spaceTaken = number
        spaceLeft = len(fillArea) - spaceTaken

        fillStart = -1
        fillEnd = -1

        direction = "None" # Direction to go in, Left to right or right to left when filling
        if numIndex + number > len(indexSlice):
            direction = "RTL"
        elif numIndex - number < 0:
            direction = "LTR"
        elif number == 1: # Special edge case. The single one already supplied ALREADY meets the number. Hence don't do nuthing. Except sorround it with Xs
            numberIndicesPair = (numIndex-1, numIndex+1)
            if numberIndicesPair[0] < 0:
                numberIndicesPair[0] = 0

            if numberIndicesPair[0] >= len(indexSlice):
                numberIndicesPair[0] = len(indexSlice)-1

            self.coverWithXs(indexSlice,numberIndicesPair)
            return indexSlice 
        else: # We are somewhere in the middle. Hence you kinda of can't do the single num side to side. Basically we can't add any new 1s
            return indexSlice 


        if direction == "LTR":
            fillStart = numIndex
            fillEnd = number
        else:
            fillStart = len(indexSlice) - number
            fillEnd = numIndex

        fillArea[fillStart:fillEnd] = 1

        retArray = np.copy(indexSlice)
        
        mask = (retArray == 0)
        retArray[mask] = fillArea[mask]
        
        # Now before returning, check to see if that number became satisfied with the run of 1s (its complete)
        startOneIndex = numIndex
        numOfOnes = 0
        if direction == "LTR":
            for i in range(numIndex,len(retArray)):
                if retArray[i] == 1:
                    numOfOnes += 1
                else:
                    break
        else:
            for i in range(len(retArray)-1,numIndex-1,-1):
                if retArray[i] == 1:
                    numOfOnes += 1
                else:
                    break
        if numOfOnes == number: # IT means we have satisfied THAT number, hence put Xs around it
            print("COVERD WITH XS")

    # Check if a row/col can be filled and its return its solving type
    def checkSolvableRowCol(self, numbers, length, rowIndex=-1, colIndex=-1):
        """
        numbers: array of numbers for that row/col
        length: length of the row/col. This should always remain the same for EACH row or COLUMN. Because every row's lenght is the same and every column's length is the same. 
            HOWEVER row length doesn't necessary equal Column length. because you could have a 5x3 grid instead of a square 10x10 grid
        rowIndex: the row to look at in self.grid
        colIndex: the col to look at in self.grid

        Output: An array of size number of rows/column where each entry tells you how "solvable" that row/column is.
            SIMPLE_SOLVE: You can fully complete that row/col has enough numbers to complete that col/row. For example, if you had a [5,5] to fill WITH a 11 lenght row, then its a SIMPLE solve. Or a [11] in 11 length or a [1,3,5] in 11
            SOLVABLE_PARTIAL_FILLED: Its solvable AND it already has been partially filled
            SOLVABLE_EMPTY: Its solvable but hasn't been touched yet
            UNSOLVABLE_PARTIAL_FILLED: Its not solvable but has been partially filled before. This means that you physically cannot fill any more spots its impossible
            UNSOLVE_EMPTY: Its unsolved and empty. So there is not enough information available to be able to solve it.

            As you can see there are quite a few status. The statuses can also chaneg overtime, BUT the simple solve is a status that can only be arrived at once. Only at the beginning of the nonogram. And afterwards that row/col is solved
        """
        # Space taken....
        # This is calculated by finding the MINIMUM number of spaces required to fit all the numbers in the row/col array. For example, to do [1,5,2] you'd need 10 spaces, to do [5,5] you'd need 11 spaces
        spaceTaken = sum(numbers) + len(numbers) -1

        # If there exists a number 1 in any of the rows/columns it means it had been partially filled. Hence change bool status
        if rowIndex != -1:
            if 1 in self.grid[rowIndex]:
                isPartiallyFilled = True
            else:
                isPartiallyFilled = False
        elif colIndex != -1:
            if 1 in self.grid[:, colIndex]:
                isPartiallyFilled = True
            else:
                isPartiallyFilled = False

        if spaceTaken == length:
            return "SIMPLE_SOLVE"
        elif spaceTaken > math.floor(length/2):
            # Potentially solvable, check to see if the space remaining can be covered with a 
            # number if subracted from the left side
            if max(numbers) > (length-spaceTaken): 
                if isPartiallyFilled:
                    return "SOLVABLE_PARTIAL_FILLED"
                else:
                    return "SOLVABLE_EMPTY"
            else:
                if isPartiallyFilled:
                    return "UNSOLVABLE_PARTIAL_FILLED"
                else:
                    return "UNSOLVE_EMPTY"
        elif len(numbers) == 1: # In this case, the numbers array only has 1 entry, meaning its unsolvable off the jump
            return "UNSOLVE_EMPTY"
        else:
            # If it is unsolvable, but it is partially filled already
            if isPartiallyFilled:
                return "UNSOLVABLE_PARTIAL_FILLED"
            else:
                return "UNSOLVE_EMPTY"
        

    # Cover a subsection with Xs (2s)
    def coverWithXs(self, indexSlice: list, subset: tuple) -> None:
        """
        This function TAKES a indexSlice and just fills it with 2s... to denote Xs. IT DOES NOT RETURN ANYTHING, it just works off of the reference to the list it gets.
        ONLY TAKES lists. Not np arrays

        Input: 
            indexSlice: an array in gridArray used to represent a subsection in some row/col filled with 0, 1s and/or 2s. For example, [0,0,0,2,1,0..]. NOte it ASSUMES the input indexSlice DOES NOT have any 1s or 2s
            subset: a tuple representating the start and end indices of indexSlice. So (start, end). To signify what subsection to insert 2s into
        Output:
            None: The indexSlice with all 0 spaces filled with 2s

            For example, Input = [2,1,0,0]
                        Output = [2,1,2,2]
        """
        
        for i in range(subset[0], subset[1]+1):
            if indexSlice[i] == 0:
                indexSlice[i] = 2

    

    # Function used to check quadrants in an index, to try to either 1) gurantee fill some spots 2) Or remove some qudrants or 3) do nothing.
    # It takes an indexSlice which inherently already HAS a bunch of 2s in it. Since 2s help to cut the indexSlice into quadrants. So no 2s means it treats the whole indexSlice as one big quadrant. Which is the same as doing a solve along the 
    # entire row/col using the numbers provided
    # It also doesn't work/care if the indexSlice already has 1s in it. The quadrant function only looks for 2s
    # The behaviour of looking for 1s and caring about them, should be cared about by the filling function. Which this calls, if it finds successful quadrants which can be filled
    # It calls the fillSolvableRowCol on those quadrants wih their respective numbers
    def checkQuadrants(self, indexSlice: list, numbers: list) -> None:
        """
        Input: 
            indexSlice: an array in gridArray used to represent some col/row filled with of 0s (lank spaces), 1s (filled spots) and/or 2s (Xs). For example, [0,0,0,1,1,0,0,2..]
            numbers: An array of numbers used to represent the numbers which need to fill that row/col. For example, numbers array [1,2,3] can be represented in the indexSlice [0,1,0,1,1,0,1,1,1]
        
        Output: 
            indexSlice: The indexSlice with either some spaces filled with 2s (X), or with 1s (filled), or nothing
        """

        indexSliceNP = np.array(indexSlice)
        quadrants = [] # An array used to tell you the number of quadrants in indexSlice along with their length. So len(quadrants) tells you num of quadrants, whilst each element tells you the length of each quadrant
                        # For example, indexSlice [0,1,2,0,0,1,2,0] has quadrants [2,3,1]
        quadrantSlices = [] # An array used to tell you the exact slice of every quadrant. For example, if you had list [0,2,0,0,2,0,0], you have 3 quadrants... the slices would be [(0,0),(2,3),(5,6)]
        
        count = 0
        # Function used to calculate quadrants variable
        for x in indexSliceNP:
            if x != 2:
                count += 1
            elif count:
                quadrants.append(count)
                count = 0

        if count:
            quadrants.append(count)


        # Calculate quadrantSlices
        """
        sliceIndex = 0
        for quad in quadrants:
            quadrantSlices.append((sliceIndex,quad+sliceIndex-1))
            sliceIndex += quad+1
        """

        # Got this function from gpt. its a one-liner, and it is used the indexSlice slice for each quadrant
        quadrantSlices = [
            (group[0][0], group[-1][0])
            for is_not_two, group_iter in groupby(enumerate(indexSliceNP), key=lambda x: x[1] != 2)
            if is_not_two
            for group in [list(group_iter)]
            if any(val == 0 for _, val in group)
        ]
        
        
        # Now for each qudrant calculate what numbers can fit into it.

        quadrantFittings = [] # Array used to represent quadrant and what numbers can fit in them
        emptyQuadrants = [] # Array used to represent quadrants which are empty. Meaning they cannot fit any numbers at all, hence cross them off with X
        numberFound = False

        for quadIndex in range(len(quadrants)): # For every quadrant do this
            print()
            potentialQuadNumbers = self.getQuadFittings(quadrants[quadIndex],numbers)
            print("the potentialquad numbers are",potentialQuadNumbers)
            validQuadNumbers = []
            prevQuadrants = quadrants[0:quadIndex]
            nextQuadrants = quadrants[quadIndex+1::]

            for quadNumSlice in potentialQuadNumbers:
                numberSlice = numbers[quadNumSlice[0]:quadNumSlice[1]+1]
                # Now for each number slice determine which of those numbers in that list is VALID for that quadrant
                nextNumbers = numbers[quadNumSlice[1]+1::]
                prevNumbers = numbers[0:quadNumSlice[0]]

                forwardCheck = self.canNextPrevQuadFitNumbers(nextQuadrants,nextNumbers,True)
                backwardsCheck = self.canNextPrevQuadFitNumbers(prevQuadrants,prevNumbers,False)

                # Now we have identified the valid quadNumbers, append them to a new seperate list
                if forwardCheck and backwardsCheck:
                    validQuadNumbers.append(quadNumSlice)

            # Now do the valid numbers ceck
            if validQuadNumbers == []:
                # This means NO number pairs can fit there. meaning cross it off with Xs
                emptyQuadrants.append(quadrantSlices[quadIndex])
            quadrantFittings.append((quadIndex,validQuadNumbers))
    

        # Now we have quadrant fittings. To give an example of how to read it
        # Imagine you had the input indexSlice [0,0,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,0,2,0,0,0,0,0,0,0] with numbers [2,5,4].
        # You would get the quadrantFitting output [(0, [(0, 0)]), (1, [(0, 1), (1, 1), (1, 2)]), (2, [(2, 2)]).
        # This means you can fit in ....... quadrant 0, the numbersSlice (0,0)... which is just 2
        #                                   quadrant 1, the numberSlices (0,1), (1,1), (1,2) which are [2,5] [5] and [5,4] (note whilst you could ALSO fit just 2 as well, this option is not included as its a invalid option. If you did that, then the numbers 5 and 4 cannot physically fit in the last quadrant
        #                                   quadrant 2, the numberSlice (2,2) which is [4]



        # Now we have the quadrant fittings, check to see if there is a valid row/column permeutation in it. To either fill some spaces OR fill entire row.
        # To determine this, do a check to see if it is possible to create a list which uses all sets/subsets of numebrs ONLY once. 
        # For example, if you had the result [(0, [1]), (1, [2]), (2, [3])] for numbers [1,2,3]. It means every quadrant can only hold 1 element and each of it is unique. So you can just assemble it into [1,2,3] for quadrants [0,1,2].
        # This wuld result from a [0,2,0,0,2,0,0,0] list with the output being [1,2,1,1,2,1,1,1]
        # But for something like [(0, [2]), (1, [2, 5]), (2, [4])] where the numbers are [2,5,4].. you have 2 being used in both quadrant 0 and 1, meaning you cannot guranetee its placement. BUT we do know for sure
        # 4 goes into quadrant 2, so you can hopefully do a simple fill for that one. And i say hopefully as we don't know how big that quadrant actually is.

        
        numbersFrequency = np.zeros(len(numbers)) # A list of length numbers filled with numbers. Used to tell you how many times that number in the number list was seen in the quadrantFittings. Ideally
        # you would want [1,1,1,1,1] to show every number was only seen once and hence the entire row/col can be filled. A list like [2,2,1,1] means only the last 2 numbers can be used.
        # So only numbers seen only once can be "filled"/used in that quadrant

        for quadrant in quadrantFittings:
            for number in quadrant[1]: # get the number list in quadrant list
                start, end = number
                numbersFrequency[start:end+1] += 1
                

        fillableIndesSlices = []
        unFillableIndeSlices = [] # The opposite of fillableIndexSlices. Used to contain all the bad quadrants which have ambigious numbers in them. Numbers which could go into more than one quadrant. This is ued later on in this function
        
        # Now identify the quadrants WHICH have those valid numbers and do a simple fill with those quadrants ONLY

        # This function is currently being created/worked on
        for quadIndex in range(len(quadrantFittings)):
            quadrant = quadrantFittings[quadIndex][0]
            frequencyNotOne = False
            for indexPair in range(len(quadrantFittings[quadIndex][1])): # get the number list in quadrant list
                
                numOfPairs = quadrantFittings[quadIndex][1][indexPair]
                frequencySlice = numbersFrequency[numOfPairs[0]:numOfPairs[1]+1]
                frequencyNotOne = any(item != 1 for item in frequencySlice)


                if not(frequencyNotOne): # So that indexSlice contaisn numbers which exist in other quadrants
                    fillableIndesSlices.append((quadrantSlices[quadIndex],quadrantFittings[quadIndex][1]))
                else:
                    unFillableIndeSlices.append((quadrantSlices[quadIndex],quadrantFittings[quadIndex][1]))
                    break

        
        # Now after ALL OF THAT, solve using fillableIndexSlices. The first tuple in it represents the indesSlice coords AND the second tuple represents the slice of the numbers which CAN fit in that quadrant
        
        print("==========================Doing the partial Fill (checkQuadrants)========================")
        testArray = np.copy(indexSlice)
        for item in fillableIndesSlices:


            # (numberSubset) => This is a bit complicated BUT after you chop of all bad quadrants, the quadrants which remain SHOULD only have 1 tuple pair denoting the number slice. 
            # Even though i programmed it to be able to contain multiple using the format (quadrant1, [(numSlice1),(numSlice2)])... I believe its because of the logic that if numSlice2 is bad, the whole quadrant is gone.
            # But if quadrant1 exists, then it means numSlice1/2 are both unique. But based on my programming, they should have started off as being combined into a single pair anyways. If they are seperate, it means
            # ONLY ONE Of those pairs can successfully fit into the quadrants. BUT if that was the case, it means the other slice fits into another quadrant, meaning that slice gets seen in 2 quadrants making both
            # quadrants bad. Hence I don't believe a valid quadrant like the example is possible. All valid quadrants should have 1 numberSlice. 
            numberTuple = (item[1][0][0],item[1][0][1]+1)
            numberSubset = numbers[numberTuple[0]:numberTuple[1]] 
            quadrantSlice = indexSlice[item[0][0]:item[0][1]+1]

            testArray[item[0][0]:item[0][1]+1] = np.array(self.fillSolvableRowCol(numberSubset,quadrantSlice))
        print("==========================Doing of the partial Fill (checkQuadrants)============END======")

        # Now finally, fill all empty quadrants with X
        for quadrant in emptyQuadrants:
            testArray[quadrant[0]:quadrant[1]+1] = self.coverWithXs(testArray, (quadrant[0],quadrant[1]))
            #self.coverWithXs(testArray[quadrant[0]:quadrant[1]+1]) # This is commented out as this function is still being tested
        
        
        # The final test array (testArray) should return a fully filled (as much as it can be filled) array.
        # For example, if you have the indexSlice [0,0,0,0,0,0,0,0,2,0,0,0,2,0,0,2,0,0,0,0] and numbers [2,5,3,1,3]
        # It will return [1 1 2 1 1 1 1 1 2 1 1 1 2 0 0 2 0 1 1 0] which is the correct answer, as this is as much as it can do to "solve" this indexSlice with the information provided



        # Now the bad quadrants are bad because some number can go in either one of the quadrants provided. HOWEVER if there are filled cells in those quadrants already, it can help us figure out where those numbers need to go
        # For example, if i have [1,0,0,2,0,0,0] with numbers [3], idk where that 3 can go if i ignore the filled cell. BUT if i consider that filled cell, i know for sure that 3 has to go in the first quadrant, and the last
        # quadrant can be filled with Xs. That is a very optimistic and best case scenario example, but thats the idea

        """
        # First check if any of the quadrants already have 1s in them
        areBadQuadrantsFilled = [] # A list of size n where n is the size of the unFillableIndeSlices. Which tells you which quadrants cannot be solved. For example, if i have [0,0,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,2,0,0,0,0,0] with numbers [2,5,4]
                                   # Then i know for sure [4] goes into the last quadrant. Hence quadrants [7,9] are the bad quadrants. Then the areBadQuadrantsFilled is filled with bools denoting whether that quadrant's slice in indexSlice contains any filled cels (1s)                         

        for badQuad in unFillableIndeSlices:
            badQuadSlice = badQuad[0]
            # Now i have access to the badQuadrantSlice in the form of (x,y), i can pass this to a function, which can tell me whether the indexSlice[badQuadSlice] contains 1s or not
            #indexSlice[slice(*badQuadSlice)]
            start,stop = badQuadSlice
            badQuadrantStatus = self.doesIndexSlicecContainFilledCells(indexSlice[start:stop+1])
            areBadQuadrantsFilled.append(badQuadrantStatus)

        """
        
        
    
    # Helper function for checkQuadrants
    def canNextPrevQuadFitNumbers(self, quadrants: list, numbers: list, direction: bool) -> bool:
        """
        Input: 
            quadrants: quadrants in the form of [5,1,2] etc. where each number in array represents a uninterrupted length of 0s in some indexSlice, len(quadrants) tells you the how many quadrants exist in the indexSlice
            numbers: numbers in the form of [1,2,3] which tells you how many runs of 1s you need to fit in indexSlice
            direction: "True" meaning forwards, "False" meaning backwards
        Output:
            Boolean
        
        This function basically takes some quadrants and numbers AND tells you whether the numbers can all fit in the quadrants, either going backwards or forwards.
        For example, if you had quadrants [10,7], and needing to fit numbers [2,5], then the output is TRUE as quadrant 10 can hold both [2,5] AND quadrant 7 can hold [2] or [5]. However, it doesn't
        evaluate all possible permeutations and returns TRUE if any are possible. So it will stop once it can tell that [2,5] can both fit in quadrant 10, and won't check 7.
        Another example, is quadrants [4,6], which can hold [2,5] via 4 holding [2] and 6 holding [5]. In these examples i was going forwards, but it can do backwards as well.
        Which means start with quadrant 7 first and then 10 BUT also reverse numbers as well. So do quadrants [7,10] onto numbers [5,2]

        If it is not possible at all it returns FALSE
        """

        #print("=============================START==============================")
        
        if not(direction): #If we are going backwards, then reverse both quadrants and numbers
            quadrantsCopy = quadrants.copy()
            numbersCopy = numbers.copy()
            quadrantsCopy.reverse()
            numbersCopy.reverse()
        else:
            quadrantsCopy = quadrants.copy()
            numbersCopy = numbers.copy()
        
        quadCanFitNum = True
        padding = False
        for quadrant in quadrantsCopy:
            quadrantCopy = quadrant
            quadCanFitNum = True
            padding = False
            while quadCanFitNum and len(numbersCopy) != 0:
                
                quadrantCopy -= numbersCopy[0] + padding
                if padding == False: # So the first element in the while loop doesn't get +1 to the quadrant copy (for padding). But the second one does.
                    padding = True

                if quadrantCopy > 0:
                    # This means quadrant CAN hold more numbers
                    numbersCopy.pop(0)
                elif quadrantCopy == 0:
                    # This means the current number + previous can all BARELY fit in the quadrant, hence pop index and end while loop
                    numbersCopy.pop(0)
                    numIndex = 0
                    quadCanFitNum = False
                else: # This means that that quadrant cannot hold any more numbers, hence move to next quadrant
                    numIndex = 0
                    quadCanFitNum = False
                
        if len(numbersCopy) == 0: # This means that we have successfully fit all numbers into quadrants, hence return True
            #print("==============================END===============================")
            return True
            
        else:
            #print("==============================END===============================")
            return False
        
    def getQuadFittings(self, quadrant: int, numbers: list) -> list:
        """
        Input: 
            quadrant: A number whose size represents one quadrant
            numbers: numbers in the form of [1,2,3] which tells you how many runs of 1s can successfully fit into indexSlice
        Output:
            A list containing all sets of numbers which can fit in that quadrant. For example, if you had quadrant 8, with numbers [2,3,4], you can have [(2),(2,3),(3,4),(4)]
        """
        quadrantCopy = quadrant
        numbersCopy = numbers.copy()

        permeutationsArray = []
        for numIndex in range(len(numbersCopy)):
            quadCanFitNum = True
            movingIndex = numIndex
            quadrantCopy = quadrant
            while quadCanFitNum:
                if movingIndex == numIndex:
                    quadrantCopy -= numbersCopy[movingIndex]# + padding
                else:
                    quadrantCopy -= numbersCopy[movingIndex] + 1
                if quadrantCopy >= 0: # It means it can hold more items
                    permeutationsArray.append((numIndex,movingIndex))
                    movingIndex += 1
                    if movingIndex >= len(numbersCopy):
                        # It means it can hold all numbers from that number onwards, hence set quadCanFitNum to True
                        quadCanFitNum = False
                else:
                    quadCanFitNum = False

        return permeutationsArray

    # Helper function for checkQuadrants
    def doesIndexSlicecContainFilledCells(self, indexSlice: list) -> bool:

        """
        Input: 
            indexSlice: A list which is essentially a subset of a row/col. Containing a list of 0s and potentially 1s
        Output:
            Boolean: Telling whether that list contains atleast 1 filled cell (1s)

            For example, if i have the indexSlice [0,0,1,0] returns True
                                                but [0,0,0,0] returns False
        """

        if 1 in indexSlice:
            return True
        else:
            return False

    # Helper function for canNumbersFitinIndexSlice. It takes the indexSlice and a number, and tries to fill it by going from left. Purposelly trying to take
    # the least amount of space possible to fill. This is a really important note, read the comments on this func for more
    #
    # This function is important as it can evaluate whether a number can successfully fit into a row/col or subset of row/col If that row/col already has a filled cell
    def singleNumLeftFill(self, indexSlice: list, number: int, isLastNum: bool) -> list:
        """
        This function basically takes a indexSlice WHICH HAS ATLEAST 1 number in it, and does a left fill with it, to fill with the least amount of space possible.
        For example, if i have the input [0,1,0,1,0,0,0] with number [2]. it does a left-most fill and returns [0,1,0,1,0,0,0].
        However it is also smart, and takes into account filled cells, to make the correct decision, if doing a left most fill ruins the output.

        For example, lets say i have [0,1,0,0,0,0,1] with [6], if i do a normal left most fill, id get [1,1,1,1,1,1,1], which leaves me with 7, instead of 6.
        So i now know i have to join my 6 runs of 1s with the 1 which already exists in the array instead, and it does so, by next trying to take into account all uninterrupted runs of 1s already in 
        the function
        Like for example, if i had [0,1,0,0,0,0,1,1] then i know for sure it cannot be satisified
        Another example, is [1,0,1] with [2]. No matter what i do, i can never satisfy this. Hence just exit out, and return []

        INPUT:
            indexSlice: the list in form [0,0,0,1,0,0] etc and it has atleast 1 1s in it
            number: the number to try to fit
            isLastNum: this is used to tell this function whether this is the last number which needs to be fitted into the array. This is important, as it always leaves room for another number
                    If this is the last number, it needs to envelop the leftover uninterrupted 1s.
                    For example, if i had [0,0,0,0,1,0,1] with [3] i could easily fit that to the left with [1,1,1,0,1,0,1]. But instead i need to output [0,0,0,0,1,1,1] as i need to remove all uninterrupted runs of 0s

        OUTPUT:
            outputList: The same list, but with a left side fill done to it. This value can be NONE if the number cannot successfully fit into indexSlice
            nextPos: The position from which the next set of runs of 1s this function will need to look from to insert more 1s. Assuming outputList is not None, this value can never be None.
            It could be invalid. Like for example if i had [1,0] with [2] becomes [1,1].. I THEN cannot fit any more numbers in here, but nextPos will still return the nextPos (in this case 4).
            The nextPos validation is done by the caller function
        """

        indexSliceEmpty = [0] * len(indexSlice)

        filledCellsStartPositions = []
        for i, val in enumerate(indexSlice):
            if val == 1 and (i == 0 or indexSlice[i-1] == 0):
                filledCellsStartPositions.append(i)

        # Identify the first 2 uninterrupted runs of numbers in the array. I don't necessarily need to identify the first 3 or 4 etc BECAUSE any more uninterrupted 1s will automatically be covered
        # However i need to test this more to see if this is definitely true
        firstNumPos, secondNumPos = (filledCellsStartPositions + [None])[:2] # The extra none is incase there is only 1 runs of filledcells in the array
        
        mergedList = []
        if not(isLastNum):
            if number < firstNumPos:
                # Then im in CHECK 1. And the number can successfully be fitted BEFORE the first filled cell
                # For example, [0,0,0,1,0,1] with [2] works with output [1,1,0,1,0,1]
                
                indexSliceEmpty[0:number] = [1] * len(indexSliceEmpty[0:number])
            else:
                if number >= firstNumPos:
                    # Then im in CHECK 2. And the number NEEDS to involve the first filled cell at least
                    # For example, [0,1,0,0,1] with [2]

                    # This is the same as CHECK 1, but now i need to check if i ended up involving the SECOND filled cell when i did this
                    # But considering this ALSO check if there even is a secondNumPos
                    if secondNumPos != None and(secondNumPos-firstNumPos+1) <= number and number+1 >= secondNumPos:
                        # So we did combine the first 2 runs of 1s. And your in CHECK 3. For example, [0,1,0,0,0,0,1] with [6] or [0,0,1,0,0,0,0,1] with [7]
                        # So in this case, just connect the 2 filledCells and push the remainder to the left OR right depending on where you have space available. If i have [0,0,0,1,0,0,0,0,1,0,0,0] with [7] i add a extra 1 to the left,
                        # But if im at [1,0,0,0,0,1,0,0,0] i go to the right
                        remainderSpace = number - (secondNumPos-firstNumPos+1)
                        firstNumPos -= remainderSpace # I push firstNumPos to as left as it can go
                        if firstNumPos < 0:
                            remainderSpace = abs(firstNumPos) # if i go to the negatives, it means i still have space leftover
                            firstNumPos = 0
                        else:
                            remainderSpace = 0
                        secondNumPos += remainderSpace # So i instead add whats leftover to the secondNumPos

                        # Now i do a error check to see if secondNumPos+1 is actually still < len(indexSlice). Because otherwise its invalid because it means that the total space numbers needs to take up,
                        # Cannot actually fit within indexSlice
                        if secondNumPos <= len(indexSlice):
                            indexSliceEmpty[firstNumPos:secondNumPos+1] = [1] * len(indexSliceEmpty[firstNumPos:secondNumPos+1])
                        else:
                            return None
                    else:
                        # I didn't involve the second filled cell
                        if number == firstNumPos:
                            # This means that i HAVE to connect them, with 1 space remaining in the front
                            # For example, [0,0,0,0,1,0,0,0,0,0] with [4] which becomes [0,1,1,1,1,0,0,0,0,0]
                            indexSliceEmpty[1:number+1] = [1] * len(indexSliceEmpty[0:number])
                        else:
                            # Otherwise just go from 0 to the number AND the firstNumPos should automatically be connected
                            # within it
                            indexSliceEmpty[0:number] = [1] * len(indexSliceEmpty[0:number])
        else:
            # In this case we want to connect ALL the filled cells together as to not leave any behind because there are no numbers coming up after this fill
            # So to do this, find the first filled cell and the last filled cell and combine them, and then see if they satisfy the number which needed to be fit in the indexSlice
            # 
            # Now reverse the indexSlice and find the first 1 in it
            indexSliceReversed = indexSlice[::-1]
            lastFilledCell = indexSliceReversed.index(1)

            # Now unreverse it and convert firstReversedFilledCell back its normal orientation counterpart to find the last filled cell
            lastFilledCell = len(indexSlice) - lastFilledCell

            # And now just do a left fill
            firstNumPos = lastFilledCell - number
            if firstNumPos < 0:
                remainderSpace = abs(firstNumPos) # if i go to the negatives, it means i still have space leftover
                firstNumPos = 0
            else:
                remainderSpace = 0
            lastFilledCell += remainderSpace # So i instead add whats leftover to the secondNumPos to push to the right

            indexSliceEmpty[firstNumPos:lastFilledCell] = [1] * len(indexSliceEmpty[firstNumPos:lastFilledCell])

        # If i made it this far, it means that indexSliceEmpty is full of values as otherwise i would have hit the return statements above
        # So i can merge indexSlice with indexSliceEmpty
        mergedList = [a | b for a, b in zip(indexSliceEmpty, indexSlice)] # Got this code from gpt as well
            

        # Now after doing this,
        # I need to check whether the final mergedList does actually contain a valid run of number. 
        # AS IN, does the first run of 1s in mergedList = number
        # This IS important to verify, because firstNumPos and secondNumPos don't account for HOW long there runs of 1s
        # actually are. Meaning its very possible, thats its impossible to fit certain numbers
        # For example, if i had [0,0,1,1,1,0,1] with [2]. Then i would return [0,1,1,1,1,0,1] as the indexSliceEmpty becomes [0,1,1,0,0,0,0]
        # This means i cannot in any way fit [2] hence return empty. 
        # 
        # Ontop of this, also return where to look next when looking to fill the spaces in indexSlice.
        # For example, if you consider the example, [0,1,0,0,1,0] with [3].. it outputs [1,1,1,0,1,0] and for my next number, i need to look at fitting from the index 4 and above.
        # Since i already satisfied [3] and thats where to start next to fit another number after 3. If i set index to be smaller than 4 (3) than it would overlap with the 3 i already satisfied,
        # thereby destroying it

        first = mergedList.index(1)
        length = next((i - first for i, v in enumerate(mergedList[first:], first) if v != 1), len(mergedList) - first)
        lastFilledCell = first + length + 1

        if length != number:
            # It was impossible to fit [2] into [0,0,1,1,1,0,1]. So return empty
            return None
        else:
            return (mergedList, lastFilledCell)
            

    # Helper function for checkQuadrants
    # Work in progress as I want to combine this function and getQuadFittings together as they essentially perform the same function. This works for quadrants which are filled
    # and getQuadFittings works for quadrants which are not
    def canNumbersFitinIndexSlice(self, indexSlice: list, numbers: list) -> list:
        """
        This is a helper function for checkQuadrants. It takes a quadrant as input (in the form of indexSlice). This quadrant can DEFINITELY fit the numbers input into it.
        For example, if i had [0,0,0,0,0] then [1,3] can fit into here. But this is PROVIDED that quadrant slice doesn't have 1s in unusual places. For example, if i had 1s like this [1,1,0,0,0]
        then the the 1 in [1,3] cannot fit into that indexSlice. As such, this function's job is to check that indexSlice and determine what subset of numbers can fit into it

        Input: 
            indexSlice: A list of numbers which has atleast 1 filled cell
            numbers: A list of numbers WHICH CAN DEFINETLY fit in indexSlice assuming that indexSlice has no 1s in odd places
                        
        Output:
            numbersSliceList: A list size 3 of list of tuples representing the slice of numbers which cannot fit in that indexSlice. I say list, because depending on the numbers and indexSlice, more than
                              a couple of numbers could not fit. If it cannot successfully fit all the numbers, then an empty list [] is returned.
                              And i say size 3, because i also output the numbers which cannot fit in the current indexSlice the prev or next quadrants, to denote they have to fit into the next or prev quadrants
                              For example, i have input [1,1,0,0,0,0,0], and numbers [1,2,2], i return output [((0,0),(1,2),(None,None)), ((0,1),(2,2),(None,None))]. 
                              This basicaly means that the number [1] (0,0) has the fit in the previous quadrant, then (1,2) (which are numbers [2,2]) can fit BUT also ontop of that,
                              the quadrant could also just only fit [2] (2,2) as well, and the previous quadrant needs to fit [1,2] (0,1). And the next quadrant doesn't need to fit anything hence (none, none)
            
        """

        # These are the steps to take to figure out how exactly to determine this.
        # You are trying ALL POSSIBLE permeuations. Both from left and right. So if i have numbers [3,1,2,5], i should be outputting [3,1,2,5] [1,2,5] [2,5] [5] [3,1,2] [3,1] [3]. This represents the maximum extent of the output.
        # If any of these sequences fails, then break and remove them from the output. AND the previous/next quadrants should get the OPPOSITE of these sequences as their input. So for example, one element in the output array
        # could look like ([3,1],[2],[5]) (i used the numbers themselves instead of their indicies for readability purposes)
        # 1) First you need to find the FIRST filled cell (1s) and determine how much space exists before that cell. This is done to figure out whether i can fit the first number behind it or not
        #      1a) If it can, then fit it before the first runs of 1s
        #      1b) If that first number cannot fit before the first 1s, then it means it must overlap with ATLEAST the first filled cell and any more which may exist afterwards.
        # 2) After this, you should have successfully determined whether the first number can/cannot fit. Afterwards, do the same for the other remaining numbers as well, by again identifying the next filled
        #    cell and seeing whether the next number goes behind it or not. Do this until you finish placing all the numbers. And at the end, check to see if the final list is valid. As in, does it satifsy all the
        #    numbers
        
        outputArray = []
        #runsOfFilledCells = self.countRunsOfFilledCells(indexSlice)

        # This function could possibly be replaced with the getQuadFittings function
        def enumerateNumbers(indexSliceFuncCopy: list, numbersFuncCopy: list, returnArray: list, isReversed: bool = False) -> None:
            for numIndex in range(len(numbersFuncCopy)): # First go forwards
                # First check whether those number fit into indexSlice without causing problems. When i say problems this is what i mean...
                # For example, if i had [0,1,0,1,0,0,0] with [3,2] those can easily fit with [0,1,1,1,0,1,1] HOWEVER if i try to fit only [2] that wouldn't work. As i have a remaining 1s in that array
                # which are just sitting there, waiting to be used. Hence i need to check this
                
                #==========================================================
                #==========================================================
                #==========================================================
                # Haven't implemented this but will do later
                # Code here will reduce the number of unecessary for loop which
                # would be testing a subset of numbers which cannot successfully 
                # ever fit into a quadrant 
                #==========================================================
                #==========================================================
                #==========================================================


                indexSliceCopy = indexSliceFuncCopy.copy() 


                fillIndexStart = 0
                numbersSatisfied = True
                currentNumbers = numbersFuncCopy[numIndex::]
                prevNumbers = numbersFuncCopy[:numIndex]
                nextNumbers = []
                for oneIndex in range(numIndex,len(numbersFuncCopy)):
                    if not(numbersSatisfied):
                        break
                    result = self.singleNumLeftFill(indexSliceCopy[fillIndexStart::],numbersFuncCopy[oneIndex], False if oneIndex+1 < len(numbers) else True)
                    
                    # Now i have the result. If it returns None. It means that number was impossible to fit into the indexSlice. If i don't, it means i can successfully put the values
                    # into indexSliceCopy AND fillIndexStart (because the result[0] CAN be null, but the result[1] can never be none. Althought it could be invalid)
                    
                    if result != None: # Number cannot fit into indexSlice
                        indexSliceCopy[fillIndexStart::] = result[0]
                    else:
                        numbersSatisfied = False
                        currentNumbers = numbersFuncCopy[numIndex:oneIndex+1]
                        nextNumbers = numbersFuncCopy[oneIndex+1::]
                        break

                    fillIndexStart += result[1]
                    # First check whether fillIndexStart > len(indexSlice). This is important, because fillIndexStart moves up to accomodate ALL 
                    # numbers taking up least amount of space. So if fillIndexStart > len(indexSlice) then it means more numbers cannot fit
                    
                    if fillIndexStart < len(indexSliceCopy): # This is used to check whether i can physically fit more numbers into indexSlice. If i cannot then break as my next numbers have no chance
                        if 1 not in indexSliceCopy[fillIndexStart::] and oneIndex+1 < len(numbers): # This is used to check whether indexSliceCopy has more 1s still in there. This is important as the singleNumLeft function only works if there
                                                                    # are. If no, then manufacture them in by putting them into the first index in indexSliceCopy. However only do this if there is an another number left to try to fit
            
                            indexSliceCopy[fillIndexStart] = 1
                    else:
                        numbersSatisfied = False
                        currentNumbers = numbersFuncCopy[numIndex:oneIndex+1]
                        nextNumbers = numbersFuncCopy[oneIndex+1::]
                        break
                
                # Now if i made it this far, it means that either there was a break so the next/current number couldn't fit OR my whole numbers were successfully added to the list
                # HOWEVER this doesn't mean the final currentNumbers output is correct. As the run of numbers in the indexSlice MUST equal currentNumbers.
                # AKA indexSlice must be "solved" for currentNumbers. If it doesn't, then just skip forward and don't append this to the array
                
                if self.isIndexSliceCompleted(indexSliceCopy,currentNumbers):
                    if isReversed:
                        nextNumbers = nextNumbers[::-1]
                        currentNumbers = currentNumbers[::-1]
                        prevNumbers = prevNumbers[::-1]

                    returnArray.append((prevNumbers if not(isReversed) else nextNumbers,currentNumbers,nextNumbers if not(isReversed) else prevNumbers))

        
        # I put the main for loop inside a function (enumerate). As i need to go backwards AND fowards
        # What i mean is that for example,  if i have [2,5,1,7,9].. and i go forwards i get [2,5,1,7,9] [5,1,7,9] [1,7,9] [7,9] [9]
        #                               And if i go backwards i get [2,5,1,7,9] [2,5,1,7] [2,5,1] [2,5] [2]

        enumerateNumbers(indexSlice, numbers, outputArray, False) # First go fowards
        enumerateNumbers(indexSlice[::-1], numbers[::-1], outputArray, True) # Now go backwards
  

        return outputArray

            
    # Helper function for specifically canNumbersFitinIndexSlice()
    def countRunsOfFilledCells(self,indexSlice: list) -> list:
        """
        You give it a list of 0s and 1s and it returns a numbers list which tells you how many uninterrupted runs there are AND their length in order.
        For example, [0,1,1,0,1,0,1,1,1] returns [2,1,3]

        INPUT:
            indexSlice: a row/col or a sliced row/col in the form of 1s and 0s and 2s. It ignores 2s however
        OUTPUT:
            List: the list of uninterrupted runs and their length from indexSlice
        """

        currentRun = 0
        allFilledCellsLengths = []
        for cell in indexSlice:
            if cell == 1:
                # Run has started/was going
                currentRun += 1
            elif cell == 0 and currentRun > 0: # This means a previously incrementing run just ended, so append it to the list and restart
                allFilledCellsLengths.append(currentRun)
                currentRun = 0
        # If i reach the end, there could still be a run which was being incremeneted, but the for loop didn't register
        if currentRun > 0:
            allFilledCellsLengths.append(currentRun)

        return allFilledCellsLengths 

        
    # Helper function for the entire algorithm. It is used to check whether a row/col or a subset of a row/col is satisifed with the numbers provided
    def isIndexSliceCompleted(self, indexSlice: list, numbers: list) -> bool:
        """
        It takes a indexSlice (either a whole row/col or a sliced row/col) with numbers
        and it will tell you whether the numbers satisfy that indexSlice

        INPUT:
        OUTPUT:
        """

        newNumbers = self.countRunsOfFilledCells(indexSlice)
        return newNumbers == numbers


    # This function is used to remove the spaces in a given arraySlice which have spots on it WHICH cannot be reached whatsoever. AKA, spots where we should put X's instead of Os.
    def removeUnreachableSpaces(self, arraySlice, numbers):

        """
        arraySlice: reference to the array
        numbers: list of numbers in format [x,x,x...]
        """

        arraySliceCopy = np.array(arraySlice)
        newArray = np.full(len(arraySlice), 2, dtype=int)
        oneIndices = []


        for i in range(1,len(arraySlice)):
            if (arraySlice[i] == 1 and arraySlice[i-1] == 0) or (arraySlice[i] == 0 and arraySlice[i-1] == 1):
                oneIndices.append(i)
        for j in range(len(numbers)):
            space = numbers[j] - (oneIndices[(j*2) +1] - oneIndices[(j*2)])
            oneIndices[(j*2)] -= space
            oneIndices[(j*2) +1] += space

            newArray[oneIndices[j*2]:oneIndices[(j*2) +1]] = 0
        
        
        copyOfArray = np.copy(arraySlice)

        return newArray+copyOfArray
        

# Example code. This is an example solvable nonogram
cols = [[4,2],[6,1,1],[3,3,3],[2,3,1,1,1],[8,1],[6,3],[4,5],[4,5],[10],[9],[8,2],[6,3],[1,1,4,3],[2,3],[3,2]]
rows = [[3],
        [2],
        [3,3,1,1],
        [5,5],
        [3,9],
        [2,10],
        [2,10],
        [7,5],
        [2,2,5],
        [3,5],
        [1,5],
        [1,1,4,2,2],
        [3,3,5],
        [1,1,1,3],
        [2,1]]

exampleNonogram = nonogramEncoding((15,15), rows, cols)
nono1 = nonogram_solver((15,15), rows, cols)


# Currently working on enumerateNumbers and checkQuadrants functions