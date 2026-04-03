#!/usr/bin/env python3
"""A simple Snake game using the curses library."""

import curses
import random


def main(stdscr):
    # Setup
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(100)

    # Colors
    curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_YELLOW, curses.COLOR_BLACK)

    sh, sw = stdscr.getmaxyx()

    while True:
        result = play_game(stdscr, sh, sw)
        if not result:
            break


def play_game(stdscr, sh, sw):
    # Create game window with border
    win = curses.newwin(sh, sw, 0, 0)
    win.keypad(True)
    win.nodelay(True)
    win.timeout(100)
    win.border()

    # Initial snake position (middle of screen)
    snake = [
        [sh // 2, sw // 4],
        [sh // 2, sw // 4 - 1],
        [sh // 2, sw // 4 - 2],
    ]

    # Initial food position
    food = place_food(snake, sh, sw)
    win.addch(food[0], food[1], "*", curses.color_pair(2) | curses.A_BOLD)

    direction = curses.KEY_RIGHT
    score = 0
    speed = 100

    while True:
        # Draw score
        score_text = f" Score: {score} "
        win.addstr(0, sw // 2 - len(score_text) // 2, score_text, curses.color_pair(3) | curses.A_BOLD)

        key = win.getch()

        # Quit on 'q'
        if key == ord("q"):
            return False

        # Change direction (prevent reversing)
        if key == curses.KEY_UP and direction != curses.KEY_DOWN:
            direction = curses.KEY_UP
        elif key == curses.KEY_DOWN and direction != curses.KEY_UP:
            direction = curses.KEY_DOWN
        elif key == curses.KEY_LEFT and direction != curses.KEY_RIGHT:
            direction = curses.KEY_LEFT
        elif key == curses.KEY_RIGHT and direction != curses.KEY_LEFT:
            direction = curses.KEY_RIGHT

        # Calculate new head position
        head = snake[0][:]
        if direction == curses.KEY_UP:
            head[0] -= 1
        elif direction == curses.KEY_DOWN:
            head[0] += 1
        elif direction == curses.KEY_LEFT:
            head[1] -= 1
        elif direction == curses.KEY_RIGHT:
            head[1] += 1

        # Check collisions with walls
        if head[0] <= 0 or head[0] >= sh - 1 or head[1] <= 0 or head[1] >= sw - 1:
            return game_over(stdscr, sh, sw, score)

        # Check collision with self
        if head in snake:
            return game_over(stdscr, sh, sw, score)

        snake.insert(0, head)

        # Check if food eaten
        if head == food:
            score += 10
            food = place_food(snake, sh, sw)
            win.addch(food[0], food[1], "*", curses.color_pair(2) | curses.A_BOLD)
            # Speed up slightly
            speed = max(50, speed - 2)
            win.timeout(speed)
        else:
            tail = snake.pop()
            win.addch(tail[0], tail[1], " ")

        # Draw snake
        win.addch(snake[0][0], snake[0][1], "#", curses.color_pair(1) | curses.A_BOLD)
        for segment in snake[1:]:
            win.addch(segment[0], segment[1], "o", curses.color_pair(1))

    return False


def place_food(snake, sh, sw):
    while True:
        food = [random.randint(2, sh - 3), random.randint(2, sw - 3)]
        if food not in snake:
            return food


def game_over(stdscr, sh, sw, score):
    stdscr.clear()
    msgs = [
        "GAME OVER",
        f"Final Score: {score}",
        "",
        "Press 'r' to play again",
        "Press 'q' to quit",
    ]
    for i, msg in enumerate(msgs):
        y = sh // 2 - len(msgs) // 2 + i
        x = sw // 2 - len(msg) // 2
        if i == 0:
            stdscr.addstr(y, x, msg, curses.color_pair(2) | curses.A_BOLD)
        elif i == 1:
            stdscr.addstr(y, x, msg, curses.color_pair(3) | curses.A_BOLD)
        else:
            stdscr.addstr(y, x, msg)
    stdscr.refresh()
    stdscr.nodelay(False)
    while True:
        key = stdscr.getch()
        if key == ord("r"):
            stdscr.nodelay(True)
            return True
        elif key == ord("q"):
            return False


if __name__ == "__main__":
    curses.wrapper(main)
