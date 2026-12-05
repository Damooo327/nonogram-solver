## Nonogram Solver

This a nonogram puzzle solver I am building.
I was inspired to make this because i enjoy solving nonograms. But with that said, they are also a fairly repetitive puzzle as well.
As in, once you know how to solve them, a lot of them become easy to solve if you know what kind of clues to look out for.
And because they are fairly repetitive, i thought it would be a fun challenge to create a automatic solver for these puzzles.

My goals for making the solver was just
1) Try to do so without consulting other resources since I'm not necessarily trying to create the fastest solver
2) Try to make it fairly fast by finding as many shortcuts as i can.

This solver is modeled mostly around how humans solve these puzzles as well. By looking through each row/col and trying to priorities rows which have a lot of information encoded on them, 
And rows/col which after you solve them, effect a lot of other rows/col as well. Potentially helping to solve the nonogram in a much faster way. And i bring this up, as there
are a lot of ways to solve the same nonogram. And the fastest way is usually achieved by picking the "best" row/col to solve after each look at the overall nonogram. 
I am trying to create some sort of priority queue to do this but this is still yet to be implemented

The second strategy is to split the rows/col into quadrants. Quadrants which each have their own sets of numbers they are trying to "solve" without having any awareness
of other quadrants all within the same row/col. This can inherently reduce the number of operations you need to do between each row. And works similar to a merge sort 
since are basically reducing the working list size and recombining it in the end. However this is a bit more difficult to do right as you still need to determine what numbers go into
each quadrants first. So there is a lot of prep work to be done on the nonogram before you can start "solving" it. And depending on the implementation, you could end up 
doing the same/more work than if you had implemented a simple row/col solver. However this idea does scale really well if the nonogram is really big (100x100 or 500x500).

This project is still in progress
