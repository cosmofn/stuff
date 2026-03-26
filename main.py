#!/usr/bin/env python3
"""
Geometry Dash Terminal Simulator
A fun, interactive terminal-based simulation inspired by Geometry Dash.
"""

import random
import time
import sys
import os
import tty
import termios
import select


class Game:
    def __init__(self):
        self.width = 60
        self.height = 15
        self.player_x = 5
        self.player_y = 0
        self.velocity = 0
        self.gravity = 0.6
        self.jump_strength = -2.5
        self.is_jumping = False
        self.obstacles = []
        self.score = 0
        self.game_over = False
        self.ground_level = 0
        self.icons = ['▓', '█', '▒', '░', '♦']
        self.current_icon = 0
        self.speed = 0.12
        
    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')
        
    def spawn_obstacle(self):
        obstacle_types = ['^', '▲', '△']  # Different spike styles
        obstacle = {
            'x': self.width,
            'y': 0,
            'type': random.choice(obstacle_types)
        }
        self.obstacles.append(obstacle)
        
    def update_player(self):
        # Apply gravity
        self.velocity += self.gravity
        self.player_y -= self.velocity
        
        # Ground collision
        if self.player_y <= self.ground_level:
            self.player_y = self.ground_level
            self.velocity = 0
            self.is_jumping = False
            
    def jump(self):
        if not self.is_jumping:
            self.velocity = self.jump_strength
            self.is_jumping = True
            self.current_icon = (self.current_icon + 1) % len(self.icons)
            
    def update_obstacles(self):
        # Move obstacles left
        for obstacle in self.obstacles[:]:
            obstacle['x'] -= 2
            
        # Remove off-screen obstacles and increase score
        self.obstacles = [o for o in self.obstacles if o['x'] > -2]
        
        # Spawn new obstacles randomly
        if random.random() < 0.08 and (not self.obstacles or self.obstacles[-1]['x'] < self.width - 15):
            self.spawn_obstacle()
            
    def check_collision(self):
        player_hitbox = {
            'x': self.player_x,
            'y': self.player_y,
            'width': 2,
            'height': 2
        }
        
        for obstacle in self.obstacles:
            if (abs(player_hitbox['x'] - obstacle['x']) < 2 and 
                player_hitbox['y'] <= 1):
                return True
        return False
        
    def render(self):
        self.clear_screen()
        
        # Create empty grid
        grid = [[' ' for _ in range(self.width)] for _ in range(self.height)]
        
        # Draw ground
        print(f"\n  {'=' * self.width}")
        
        # Draw player
        if 0 <= self.player_y < self.height:
            try:
                grid[self.height - 1 - self.player_y][self.player_x] = self.icons[self.current_icon]
            except IndexError:
                pass
        
        # Draw obstacles
        for obstacle in self.obstacles:
            if 0 <= obstacle['y'] < self.height and 0 <= obstacle['x'] < self.width:
                try:
                    grid[self.height - 1 - obstacle['y']][obstacle['x']] = obstacle['type']
                except IndexError:
                    pass
        
        # Print the grid
        for row in grid:
            print(f"  |{''.join(row)}|")
        
        # Print ground
        print(f"  {'=' * self.width}")
        print(f"\n  Score: {self.score}  |  Press SPACE to jump  |  Press Q to quit")
        
        if self.game_over:
            print(f"\n  GAME OVER! Final Score: {self.score}")
            print(f"  Press R to restart or Q to quit")
            
    def get_input(self):
        """Handle non-blocking input using standard libraries only"""
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(sys.stdin.fileno())
            if select.select([sys.stdin], [], [], 0.01)[0]:
                ch = sys.stdin.read(1)
                if ch == ' ':
                    return 'jump'
                elif ch.lower() == 'q':
                    return 'quit'
                elif ch.lower() == 'r':
                    return 'restart'
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return None
        
    def reset(self):
        self.player_y = 0
        self.velocity = 0
        self.obstacles = []
        self.score = 0
        self.game_over = False
        self.current_icon = 0
        
    def run(self):
        print("  GEOMETRY DASH TERMINAL SIMULATOR")
        print("  Loading...")
        time.sleep(1)
        
        while True:
            if not self.game_over:
                # Get input
                action = self.get_input()
                    
                if action == 'jump':
                    self.jump()
                elif action == 'quit':
                    print("\n  Thanks for playing!")
                    break
                    
                # Update game state
                self.update_player()
                self.update_obstacles()
                
                # Check collisions
                if self.check_collision():
                    self.game_over = True
                    
                # Increase score
                self.score += 1
                
                # Render
                self.render()
                
                # Control game speed
                time.sleep(self.speed)
            else:
                self.render()
                
                action = self.get_input()
                    
                if action == 'restart':
                    self.reset()
                elif action == 'quit':
                    print("\n  Thanks for playing!")
                    break
                    
                time.sleep(0.1)


if __name__ == "__main__":
    try:
        game = Game()
        game.run()
    except KeyboardInterrupt:
        print("\n\n  Game interrupted. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n  Error: {e}")
        print("  Make sure you're running this in a terminal.")
        sys.exit(1)
