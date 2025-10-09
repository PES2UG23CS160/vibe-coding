import pygame
import random

class Ball:
    # __init__ now correctly accepts 8 positional arguments after self:
    # x, y, width, height, screen_width, screen_height, paddle_sound, wall_sound
    def __init__(self, x, y, width, height, screen_width, screen_height, paddle_sound, wall_sound):
        # Initial and current position/size properties
        self.original_x = x
        self.original_y = y
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        # Velocity and direction
        self.velocity_x = random.choice([-5, 5])
        self.velocity_y = random.choice([-3, 3])
        
        # Sound objects passed from GameEngine
        self.paddle_sound = paddle_sound
        self.wall_sound = wall_sound

    def move(self):
        """Updates the ball's position and checks for top/bottom wall collision."""
        self.x += self.velocity_x
        self.y += self.velocity_y
        
        # Wall Collision and Sound
        if self.y <= 0 or self.y + self.height >= self.screen_height:
            self.velocity_y *= -1
            self.wall_sound.play() # Play wall sound

    def check_collision(self, player, ai):
        """Checks for paddle collision, snaps position, reverses velocity, and plays sound."""
        
        # Collision with Player Paddle (left side)
        # Check if they overlap AND the ball is moving left (toward the player)
        if self.rect().colliderect(player.rect()) and self.velocity_x < 0:
            self.velocity_x *= -1
            # Snap ball to the paddle's right edge to prevent tunneling
            self.x = player.rect().right
            self.paddle_sound.play()
        
        # Collision with AI Paddle (right side)
        # Check if they overlap AND the ball is moving right (toward the AI)
        if self.rect().colliderect(ai.rect()) and self.velocity_x > 0:
            self.velocity_x *= -1
            # Snap ball to the paddle's left edge to prevent tunneling
            self.x = ai.rect().left - self.width
            self.paddle_sound.play()

    def reset(self):
        """Resets the ball to the center after a score, serving the opposite direction."""
        self.x = self.original_x
        self.y = self.original_y
        self.velocity_x *= -1 # Reverse direction for the serve
        self.velocity_y = random.choice([-3, 3])
        
    def rect(self):
        """Returns the pygame.Rect object for collision detection and rendering."""
        return pygame.Rect(self.x, self.y, self.width, self.height)
