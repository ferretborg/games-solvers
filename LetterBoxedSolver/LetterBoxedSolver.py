# This script auto-solves the 'Letter Boxed' game.
# Author: Patrick Link
# Date: 6/25/2023

# Imports
import pandas as pd
import random
import string
import re
from collections import Counter

# Config
words_file = "words_alpha.txt"
longest_word = 35
shortest_word = 3
num_sides = 4
nums_per_side = 3

# Functions
def generate_random_board():
    board_dict = {'A':[], 'B':[], 'C':[], 'D':[]}
    for i in range(board_dict.__len__()):
        for j in range(nums_per_side):
            random_chr = random.choice(string.ascii_lowercase)
            board_dict[chr(65+i)].append(random_chr)
    board = pd.DataFrame(board_dict)
    return board

def display_board(board):
    print(board)

def load_words():
    with open(words_file) as f:
        valid_words = f.read().splitlines()
    return valid_words 

class combinator:
    def __init__(self, board, possible_combos = []):
        self.possible_combos = possible_combos
        self.board = board

    def solution_tester(self):
        found_chars = []
        for char in [char for string in self.possible_combos for char in string]:
            if char not in self.board.values:
                return False
            else:
                if char not in found_chars:
                    found_chars.append(char)
            if found_chars.__len__() == num_sides * nums_per_side:
                return True
        return False

    def does_next_word_use_new_chars(self, next_word):
        next_word_chars = [char for char in next_word]
        return not set(next_word).issubset(set([char for string in self.possible_combos for char in string]))

    def combine_words(self, rest_of_words):
        if rest_of_words is None or rest_of_words.__len__() <= 0:
            return self.possible_combos
        elif self.possible_combos.__len__() == 0:
            word = random.choice(rest_of_words)
            rest_of_words.remove(word)
        else:
            word = self.possible_combos[-1]
        for next_word in rest_of_words:
            if word[-1] == next_word[0] and self.does_next_word_use_new_chars(next_word):
                self.possible_combos.append(next_word)
                if self.solution_tester():
                    return self.possible_combos
                return combinator(self.board, self.possible_combos).combine_words(rest_of_words.remove(next_word))
        # other_words = [other_word for other_word in possible_words if other_word != word]
        # for other_word in other_words:
        #     if word[-1] == other_word[0] and other_word not in self.possible_combos:
        #         self.possible_combos.append(other_word)
        #         break
        # return combinator(self.possible_combos).combine_words(possible_words.remove(other_word))

def is_word_constructable(word, board):
    word_chars = [char for char in word]
    for i in range(0, word_chars.__len__() - 1):
        columns_with_char = []
        for col in board.columns:
            if word_chars[i] in board[col].values:
                columns_with_char.append(col)
        if word_chars[i + 1] in board[columns_with_char].values:
            return False
    return True

def find_possible_words(valid_words, board, characters):
    arr_chars = set(characters)
    possible_words = []
    for word in valid_words:
        # Check if word is long enough and contains appropriate characters
        if word.__len__() >= shortest_word and set(word).issubset(arr_chars):
            # Check if word can be constructed with the board
            if is_word_constructable(word, board):
                # print("Found possible word: " + word)
                possible_words.append(word)
            # else:
            #     print("Word is not constructable: " + word)
    # Sort words by length and return
    return sorted(possible_words, key=len, reverse=True)

def add_valid_char(board, possible_chars, previous_side = None):
    other_sides = ['A', 'B', 'C', 'D']
    if previous_side:
        other_sides.remove(previous_side)
    next_side = random.choice(other_sides)
    possible_chars.append(board[next_side][random.randint(0, nums_per_side - 1)].lower())
    return possible_chars


def solve_board_possible_words_method(board, solve_in_how_many_words = 10, solve_in_how_many_attempts = 100):
    # setup
    valid_words = load_words()
    board_solved = False
    sides = ['A', 'B', 'C', 'D']
    attempts = 0

    # Generate possible char combinations
    possible_chars = []
    for side in sides:
        for value in board[side].values:
            possible_chars.append(value.lower())
    print("Possible chars: " + str(possible_chars))

    # Generate possible words
    possible_words = []
    possible_words = find_possible_words(valid_words, board, possible_chars)
    print("Possible words: " + str(possible_words))

    while True:
        # Combine words until the combinations are all exhausted or all chars are used
        possible_word_combos = combinator(board).combine_words(possible_words)

        if possible_word_combos is not None:
            print("Possible word combos: " + str(possible_word_combos))

            if possible_word_combos.__len__() > solve_in_how_many_words:
                print("Board solved, but too many possible word combinations, resetting...")
                possible_word_combos.clear()
            
            if combinator(board, possible_word_combos).solution_tester():
                return True

        if attempts >= solve_in_how_many_attempts:
            print("Max attempts reached, board may not solvable under current configuration...")
            return False
        attempts += 1
        print("Trying again, attempt: " + str(attempts))
    

# Main
def main():
    print("Starting LetterBoxedSolver...")
    print("Would you like to import a pre-existing board or generate a new one?")
    print("1. Import existing board from file")
    print("2. Generate new board")
    choice = input("Enter your choice (1 or 2): ")
    
    if choice == "1":
        # Import existing board
        print("Enter the path to your board file: ")
        board_file = input()
        board = pd.read_csv(board_file)

    elif choice == "2":
        # Generate new board
        board = generate_random_board()
    else:
        print("Invalid choice. Please enter 1 or 2.")
        pass
    
    # Set up the solve parameters
    print("Enter the number of words to solve the board: ")
    solve_in_how_many_words = int(input())
    print("Enter the number of attempts to solve the board: ")
    solve_in_how_many_attempts = int(input())
    
    # Print the board
    display_board(board)
    
    while play_again := input("Would you like to try and solve the board? (y/n): ").lower() == "y":
        # Solve the game
        solved = solve_board_possible_words_method(board, solve_in_how_many_words, solve_in_how_many_attempts)

        if solved:
            print("Board solved!")
        else:
            print("Board not solved.")
        
        # Print the board
        display_board(board)

if __name__ == '__main__':
    main()