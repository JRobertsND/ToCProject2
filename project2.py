import csv
import sys
from collections import defaultdict, deque

class Turing:
    def __init__(self, name, states, input_alphabet, tape_alphabet, start, accept, reject, transitions):
        self.name = name
        self.states = states
        self.input_alphabet = input_alphabet
        self.tape_alphabet = tape_alphabet
        self.start = start
        self.accept = accept
        self.reject = reject
        self.transitions = transitions

class Configuration:
    def __init__(self, left, state, right, parent_level, parent_index, transition_id):
        self.left = left
        self.state = state
        self.right = right
        self.parent_level = parent_level
        self.parent_index = parent_index
        self.transition_id = transition_id

def main():
    input_string = ""
    depth = 10

    filename = "input.csv"

    args = sys.argv[1:]
    if args and not args[0].startswith("--"):
        filename = args[0]
        args = args[1:]


    if "--depth" in args:
        index = args.index("--depth")
        depth = int(args[index + 1])

    turing = Turing(None, None, None, None, None, None, None, None)

    with open(filename, 'r', newline='') as csvfile:
        csv_read = csv.reader(csvfile)

        turing.name = next(csv_read)[0]
        turing.states = next(csv_read)
        turing.input_alphabet = next(csv_read)
        turing.tape_alphabet = next(csv_read)
        turing.start = next(csv_read)[0]
        turing.accept = next(csv_read)[0]
        turing.reject = next(csv_read)[0]
        turing.transitions = defaultdict(list)
        print(f'{turing.input_alphabet}')


        for row in csv_read:
            if not row:
                continue
            
            state, read, next_state, write, direction = row
            turing.transitions[(state, read)].append((next_state, write, direction))

    if "--input" in args:
        index = args.index("--input")
        input_string = args[index + 1]
        accepted = False
        while not accepted:
            for letter in input_string:
                if letter not in turing.input_alphabet:
                    print(f'Invalid input: entered value(s) not in language')
                    sys.exit(1)
            accepted = True

    configuration = Configuration("", turing.start, input_string, None, None, None)

    config_tree = [[configuration]]

    turing, config_tree, child, non_leaf_configs, total_transitions, status, curr_depth = bfs(turing, config_tree, input_string, depth)

    path_and_print(turing, config_tree, child, non_leaf_configs, total_transitions, input_string, status, curr_depth)


def bfs(turing, config_tree, input_string, depth):
    curr_depth = 0
    total_transitions = 0
    non_leaf_configs = 0
    limit = False
    status = 0
    found_accept = None

    deepest_config = config_tree[0][0] #CHANGED

    while curr_depth < depth and config_tree[curr_depth]:
        
        tree_level = config_tree[curr_depth]
        next_level = []

        for i, configuration in enumerate(tree_level):
            deepest_config = configuration  

            if configuration.state == turing.reject or configuration.state == turing.accept:
                continue

            if configuration.right:
                head = configuration.right[0]
            else:
                head = "_"
            
            if (configuration.state, head) in turing.transitions:
                transitions = turing.transitions[configuration.state, head]
            else:
                transitions = []

            non_leaf_configs += 1

            if not transitions:
                #Create reject configuration and add to next level
                reject_configuration = Configuration(configuration.left, turing.reject, configuration.right, curr_depth, i, None)
                next_level.append(reject_configuration)
                total_transitions += 1
                continue



            for transition, (next_state, write, direction) in enumerate(transitions):
                total_transitions += 1
                new_left, new_right = do_transition(configuration, write, direction)

                new = Configuration(new_left, next_state, new_right, curr_depth, i, transition)

                next_level.append(new)

                if next_state == turing.accept and found_accept is None:
                    found_accept = new

                
        curr_depth += 1
                
        config_tree.append(next_level)

        if found_accept is not None:
            status = 0
            return turing, config_tree, found_accept, non_leaf_configs, total_transitions, status, curr_depth
        
        if curr_depth >= depth:
            limit = True
            break

    if limit:
        status = 1
        return turing, config_tree, deepest_config, non_leaf_configs, total_transitions, status, curr_depth
    
    status = 2
    return turing, config_tree, deepest_config, non_leaf_configs, total_transitions, status, curr_depth


def do_transition(configuration, write, direction):
    #Write the symbol
    if configuration.right:
        new_right = write + configuration.right[1:] #Taking every original character minus the one under the head
    else:
        new_right = write

    new_left = configuration.left

    #Move along tape
    if direction == "R":
        if new_right:
            new_left += new_right[0]
            new_right = new_right[1:]
        else:
            new_left += "_"
            new_right = ""

    else:
        if new_left:
            new_right = new_left[-1] + new_right
            new_left = new_left[:-1]
        else:
            new_left = ""
            new_right = "_" + new_right

    return new_left, new_right


def path_and_print(turing, config_tree, configuration, non_leaf_configs, total_transitions, input_string, status, curr_depth):
    path = []
    while configuration is not None:
        path.append(configuration)
        if configuration.parent_level is None:
            break
        configuration = config_tree[configuration.parent_level][configuration.parent_index]
    path.reverse()

    if non_leaf_configs:
        nondeterminism = total_transitions / non_leaf_configs
    else:
        nondeterminism = 1

    print(f'Machine name: {turing.name}')
    print(f'Input string: {input_string}')
    print(f'The depth of the configurations tree is {curr_depth}')
    print(f'Total transitions simulated: {total_transitions}')
    print(f'Degree of nondeterminism (total transitions / non leaf configurations): {nondeterminism}')
    if status == 0:
        print(f'String accepted in {curr_depth} transitions')
    elif status == 1:
        print(f'The program reached its maximum depth. Execution stopped after {curr_depth}')
    elif status == 2:
        print(f'All paths lead to reject. String rejected in {curr_depth}')

    print("Here is the configuration:")
    for configuration in path:
        if configuration.right:
            head = configuration.right[0]
        else:
            head = "_"
        print(f'Left: "{configuration.left}", State: "{configuration.state}", Head: "{head}", Right: "{configuration.right[1:]}"')


if __name__ == "__main__":
    main()

        


