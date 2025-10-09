import pygame
import random
from .paddle import Paddle
from .ball import Ball

# Game Engine

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

class GameEngine:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.paddle_width = 10
        self.paddle_height = 100

        # Pygame setup and Mixer Initialization
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Pong")
        self.clock = pygame.time.Clock()

        self.initialize_fonts()
        self.sounds = self.load_sounds() # Load all sounds

        # Game objects (passing sounds to the Ball)
        self.player = Paddle(10, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ai = Paddle(width - 20, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ball = Ball(width // 2, height // 2, 7, 7, width, height, 
                         self.sounds['paddle_hit'], self.sounds['wall_bounce'])

        # Score and state
        self.player_score = 0
        self.ai_score = 0
        self.target_score = 5
        self.game_over = False
        self.running = True

    def initialize_fonts(self):
        """Initializes all necessary fonts for scoring and menus."""
        self.score_font = pygame.font.SysFont("Arial", 30)
        self.game_over_font = pygame.font.SysFont("Arial", 72)
        self.menu_font = pygame.font.SysFont("Arial", 24)

    def load_sounds(self):
        """Loads sound files or uses silent placeholders if files are missing."""
        sounds = {}
        # Create a silent placeholder sound (1-byte of silence)
        silent_sound = pygame.mixer.Sound(b'\x00')
        
        def safe_load_sound(filename):
            """Helper function to safely load a sound file with fallback."""
            try:
                # Attempt to load the actual sound file
                return pygame.mixer.Sound(filename)
            except (pygame.error, FileNotFoundError) as e:
                # Catch the error and use the silent placeholder
                print(f"Warning: Could not load sound file '{filename}'. Using silent placeholder. Error: {e}")
                return silent_sound

        # CRITICAL FIX: Explicitly reference the files inside the 'game/' subdirectory.
        # This ensures the game finds them when running from the root 'main.py' file.
        sounds['paddle_hit'] = safe_load_sound('game/paddle_hit.wav') 
        sounds['wall_bounce'] = safe_load_sound('game/wall_bounce.wav')
        sounds['score'] = safe_load_sound('game/score.wav')

        return sounds


    def handle_input(self):
        """Handles key presses for player movement and menu selections."""
        keys = pygame.key.get_pressed()
        
        if self.game_over:
            # Game Over Menu Input
            if keys[pygame.K_3]:
                self.start_new_game(3)
            elif keys[pygame.K_5]:
                self.start_new_game(5)
            elif keys[pygame.K_7]:
                self.start_new_game(7)
            elif keys[pygame.K_ESCAPE]:
                self.running = False
            return
            
        # Player Movement Input
        if keys[pygame.K_w]:
            self.player.move(-10, self.height)
        if keys[pygame.K_s]:
            self.player.move(10, self.height)

    def start_new_game(self, new_target):
        """Resets game state and starts a new match with the given target score."""
        self.target_score = new_target
        self.player_score = 0
        self.ai_score = 0
        self.game_over = False
        self.ball.reset()

    def update(self):
        """Updates game logic, including movement, scoring, and win conditions."""
        if self.game_over:
            return

        self.ball.move()
        # Collision check must happen AFTER ball movement
        self.ball.check_collision(self.player, self.ai)

        point_scored = False
        # Scoring Logic (checks if ball passed screen edges)
        # Note: We check if the ball has fully left the screen (past 0 or past width) 
        if self.ball.x <= 0 - self.ball.width: # Past player's side (AI scores)
            self.ai_score += 1
            point_scored = True
        elif self.ball.x >= self.width: # The ball's left edge reaches the screen width (Player scores)
            # Checking ball.x >= self.width is sufficient since the ball starts moving right
            self.player_score += 1
            point_scored = True

        if point_scored:
            self.sounds['score'].play()
            self.ball.reset()

        # Check for game winner
        if self.player_score >= self.target_score or self.ai_score >= self.target_score:
            self.game_over = True
            
        self.ai.auto_track(self.ball, self.height)


    def render_menu(self, screen):
        """Draws the game over message and replay menu."""
        if self.player_score >= self.target_score:
            win_text = "Player Wins!"
        else:
            win_text = "AI Wins!"
        
        message_surface = self.game_over_font.render(win_text, True, WHITE)
        message_rect = message_surface.get_rect(center=(self.width // 2, self.height // 2 - 100))
        screen.blit(message_surface, message_rect)

        menu_options = [
            ("Press [3] for Best of 3", 0),
            ("Press [5] for Best of 5", 40),
            ("Press [7] for Best of 7", 80),
            ("Press [ESC] to Exit", 140)
        ]
        
        start_y = self.height // 2 + 50
        for text, y_offset in menu_options:
            option_surface = self.menu_font.render(text, True, WHITE)
            option_rect = option_surface.get_rect(center=(self.width // 2, start_y + y_offset))
            screen.blit(option_surface, option_rect)


    def render(self, screen):
        """Draws all game elements to the screen."""
        self.screen.fill(BLACK)
        
        # Draw dividing line
        pygame.draw.aaline(screen, WHITE, (self.width//2, 0), (self.width//2, self.height))

        # Draw paddles and ball
        pygame.draw.rect(screen, WHITE, self.player.rect())
        pygame.draw.rect(screen, WHITE, self.ai.rect())
        
        if not self.game_over:
            pygame.draw.ellipse(screen, WHITE, self.ball.rect())
        
        # Draw score and target
        player_text = self.score_font.render(str(self.player_score), True, WHITE)
        ai_text = self.score_font.render(str(self.ai_score), True, WHITE)
        target_text = self.menu_font.render(f"(Target: {self.target_score})", True, WHITE)

        screen.blit(player_text, (self.width//4 - player_text.get_width()//2, 20))
        screen.blit(ai_text, (self.width * 3//4 - ai_text.get_width()//2, 20))
        screen.blit(target_text, (self.width // 2 - target_text.get_width() // 2, 20)) 

        if self.game_over:
            self.render_menu(screen)

    def run(self):
        """The main game loop."""
        while self.running: 
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

            self.handle_input()
            self.update()
            self.render(self.screen)
            
            pygame.display.flip()
            self.clock.tick(60)
            
        pygame.quit()
        pygame.mixer.quit() # Added cleanup for the mixer
