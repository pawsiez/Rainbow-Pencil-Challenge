"""
water sort puzzle / rainbow pencil challenge solver

code by @riri.hsd on instagram, hkdv code: 7g8k2j
please reach out for any questions/errors encountered/improvement suggestions!
feel free to recommend changes to my code if it's better than what i have!!

i do not give permission for this code to be altered or distributed in any way
(outside of the host website i will be using), nor do i give permission for this code
to be run through any sort of AI program/software, thank you!
this file makes mentions of "hkdv"/"hsd" and the "rainbow pencil challenge", which are all owned by Ensapia Corporation, who hold the copyright of Hello Kitty Dream Village

this program figures out how to solve a water sort puzzle or the rainbow pencil challenge minigame in hkdv/hsd

i created this bc all solvers of this type i could find online would only allow tubes with 4 units each,
only one full tube of each color, didn't solve it in the minimum # of steps possible (all of which
don't work for the rainbow pencil challenge in hkdv), or used genAI ( i hate genAI booo)

should work for ANY size water sort puzzle - any number of tubes, any number of colors, any tube height, etc

how to use:
1. type in your puzzle where directed
2. run the program
3. it tells you the moves to solve it, and tells you the minimum number of moves it takes
   (to check if the game will force you to spend coins)

(i hate listing parameters u cant make me blehhh )
"""

from collections import deque
# this is basically a list used to keep track of unsolved puzzle setups

# ⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔
#                             enter puzzle
# ⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔

# each tube is a list of colors, written from the BOTTOM to the TOP !!!!
# an empty tube is a blank list like so []
# you can name colors whatever u want, just spell them the same way
# every time (like always "red", never "Red") or it'll break TODO (i think)

while True:
    try:
        how_many_tubes = int(input("how many tubes does your puzzle have? "))
        if how_many_tubes >= 1:
            break
        print("Please enter a number greater than or equal to 1.")
    except ValueError:
        print("Please enter a valid integer.")

starting_tubes = []
for tube_number in range(1, int(how_many_tubes) + 1):
    tube_input = input(f"tube {tube_number} (bottom to top, comma separated, or leave blank if empty): ")
    if tube_input.strip() == "":
        tube_colors = []
    else:
        tube_colors = [color.strip() for color in tube_input.split(",")]
    starting_tubes.append(tube_colors)

# tube_capacity = how tall each tube is. if u leave this as None,
# it'll figure it out from your biggest tube automatically.
TUBE_CAPACITY = None

# ⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔
#                              function setup
# ⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔

def figure_out_tube_capacity(all_tubes, user_provided_capacity):
    # figures out how tall a tube can be filled to
    if user_provided_capacity is not None:
        return user_provided_capacity
    return max(len(tube) for tube in all_tubes)

def is_tube_solved(tube, tube_capacity):
    # a tube is "done" if it's empty, or totally full of one color
    if len(tube) == 0:
        return True
    if len(tube) == tube_capacity and len(set(tube)) == 1:
        return True
    return False

def is_puzzle_solved(all_tubes, tube_capacity):
    # the whole puzzle is done when every tube is done
    for tube in all_tubes:
        if not is_tube_solved(tube, tube_capacity):
            return False
    return True

def count_same_color_units_at_top(tube):
    # counts how many same-color units are stacked at the top of a tube
    # for example: ['red', 'blue', 'blue'] -> top 2 are blue, so this is 2
    if len(tube) == 0:
        return 0
    top_color = tube[-1]
    matching_count = 0
    for unit in reversed(tube):
        if unit == top_color:
            matching_count += 1
        else:
            break
    return matching_count

def can_pour(all_tubes, tube_capacity, from_tube_index, to_tube_index):
    # checks if pouring from one tube into another is allowed
    from_tube = all_tubes[from_tube_index]
    to_tube = all_tubes[to_tube_index]

    if len(from_tube) == 0:
        return False  # nothing to pour bc tube is empty

    if len(to_tube) == tube_capacity:
        return False  # no room left bc target tube is full

    if len(to_tube) > 0 and to_tube[-1] != from_tube[-1]:
        return False  # colors don't match silly :P

    # don't pour an already-finished tube into an empty one,
    # that doesn't actually help u solve anything and i think hkdv doesn't even let you lol
    if is_tube_solved(from_tube, tube_capacity) and len(to_tube) == 0:
        return False

    return True

def pour(all_tubes, tube_capacity, from_tube_index, to_tube_index):
    # pours and gives back a 'new' set of tubes
    # (doesn't touch the original one)
    updated_tubes = [list(tube) for tube in all_tubes]
    from_tube = updated_tubes[from_tube_index]
    to_tube = updated_tubes[to_tube_index]

    matching_units_at_top = count_same_color_units_at_top(from_tube)
    empty_space_in_to_tube = tube_capacity - len(to_tube)
    units_to_pour = min(matching_units_at_top, empty_space_in_to_tube)

    color_being_poured = from_tube[-1]
    for _ in range(units_to_pour):
        from_tube.pop()
        to_tube.append(color_being_poured)

    return updated_tubes, units_to_pour

def tubes_to_tuple(all_tubes):
    # converts the tubes into a format we can save in an "already done" list,
    # so it doesnt check the same setup twice
    return tuple(tuple(tube) for tube in all_tubes)

def check_puzzle_is_possible(all_tubes, tube_capacity):
    # if a color's total count doesn't divide evenly by the tube size,
    # this puzzle can never be fully solved
    color_counts = {}
    for tube in all_tubes:
        for color in tube:
            color_counts[color] = color_counts.get(color, 0) + 1

    for color, unit_count in color_counts.items():
        if unit_count % tube_capacity != 0:
            print(f"notice: there are {unit_count} units of '{color}', "
                  f"which doesn't divide evenly by the tube size "
                  f"({tube_capacity}). this puzzle might be unsolvable. check that you entered everything correctly :>")


# ⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔
#                            solving yayy :3
# ⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔

def solve_puzzle(starting_tubes, tube_capacity):
    # tries every possible pour until it finds a way to get every tube solved
    # it checks the shortest options first, so whatever answer it finds first uses the fewest moves possible
    starting_setup = tubes_to_tuple(starting_tubes)
    number_of_tubes = len(starting_setup)

    # this list is: (tube setup, the moves that got us there)
    setups_to_try = deque()
    setups_to_try.append((starting_setup, []))

    setups_we_already_tried = set()
    setups_we_already_tried.add(starting_setup)

    while setups_to_try:
        current_setup, moves_so_far = setups_to_try.popleft()

        if is_puzzle_solved(current_setup, tube_capacity):
            return moves_so_far

        # try pouring from every tube into every other tube
        for from_tube_index in range(number_of_tubes):
            for to_tube_index in range(number_of_tubes):
                if from_tube_index == to_tube_index:
                    continue
                if can_pour(current_setup, tube_capacity, from_tube_index, to_tube_index):
                    new_setup, units_poured = pour(current_setup, tube_capacity, from_tube_index, to_tube_index)
                    new_setup = tubes_to_tuple(new_setup)

                    if new_setup not in setups_we_already_tried:
                        setups_we_already_tried.add(new_setup)
                        color_poured = current_setup[from_tube_index][-1]
                        this_move = {
                            "from_tube": from_tube_index + 1,  # +1 so tubes start counting at 1, not 0
                            "to_tube": to_tube_index + 1,
                            "color": color_poured,
                            "units": units_poured,
                        }
                        setups_to_try.append((new_setup, moves_so_far + [this_move]))

    # if it runs out of stuff to try, no solution
    return None, print(f"unsolvable :< please try again")

# ⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔
#               run program and return the solution!
# ⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔⏔⏔⏔꒰᧔ෆ᧓꒱⏔⏔⏔

def print_tubes(all_tubes):
    for tube_number, tube in enumerate(all_tubes, start=1):
        print(f"  Tube {tube_number}: {tube}")

if __name__ == "__main__":
    tube_capacity = figure_out_tube_capacity(starting_tubes, TUBE_CAPACITY)

    print(f"tube capacity: {tube_capacity}")
    print("your puzzle starting layout:")
    print_tubes(starting_tubes)
    print()

    check_puzzle_is_possible(starting_tubes, tube_capacity)

    #print("\nSolving... (might take a bit for bigger puzzles, pls wait :3)\n")
    solution_moves = solve_puzzle(starting_tubes, tube_capacity)

    if solution_moves is None:
        print("Couldn't find a solution for this puzzle.")
    else:
        # since we check shorter move-sequences before longer ones,
        # whatever we find first is guaranteed to be the fewest moves
        # possible - so this really is the minimum.
        print(f"minimum number of turns needed to solve this puzzle: {len(solution_moves)}\nif this number is greater than the amount of moves you have available, you will have to restart this puzzle level\n(completely exit the minigame), or use coins to continue T^T\n")
        #TODO remove above line if cocone isnt evil and doesnt force coin spending

        # now replay the solution step by step so you can follow along
        current_tubes = [list(tube) for tube in starting_tubes]
        for step_number, move in enumerate(solution_moves, start=1):
            print(f"Step {step_number}: pour {move['units']} unit(s) of "
                  f"{move['color']} from Tube {move['from_tube']} "
                  f"into Tube {move['to_tube']}")
            current_tubes, _ = pour(current_tubes, tube_capacity, move['from_tube'] - 1, move['to_tube'] - 1)

        #print("\nFinal layout:")
        #print_tubes(current_tubes)
        # TODO uncomment previous lines if helpful

        print(f"\ni hope this helped! please contact @riri.hsd (7g8k2j) on insta with any issues :3 <3")