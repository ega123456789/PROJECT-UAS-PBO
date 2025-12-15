"""
GAME_MANAGER.PY
Class yang mengelola game state, spawning, collision, dan scoring
Demonstrasi ENCAPSULATION dalam pengelolaan game logic
"""

import pygame
import random
from game_objects import Player, Enemy, PowerUp
from constants import *


class GameManager:
    """
    Class untuk mengelola semua aspek gameplay
    ENCAPSULATION: Semua game logic ter-encapsulate di sini
    """
    
    def __init__(self):
        """Initialize game manager"""
        # Private attributes untuk game state
        self.__state = STATE_MENU
        self.__score = 0
        self.__level = 1
        self.__enemies_killed = 0
        
        # Spawn timers
        self.__enemy_spawn_timer = 0
        self.__powerup_spawn_timer = 0
        
        # Game objects
        self.__player = None
        self.__enemies = []
        self.__powerups = []
        
        # Explosion effects (for visual feedback)
        self.__explosions = []
        
        # Game over transition flag
        self.__is_transitioning_to_game_over = False
        
        # Sound callback (akan di-set dari main.py)
        self.play_sound_callback = None
    
    # ENCAPSULATION: Properties untuk akses controlled
    @property
    def state(self):
        """Getter untuk game state"""
        return self.__state
    
    @state.setter
    def state(self, value):
        """Setter untuk game state dengan validation"""
        if value in [STATE_MENU, STATE_PLAYING, STATE_PAUSED, STATE_GAME_OVER]:
            self.__state = value
    
    @property
    def score(self):
        """Getter untuk score"""
        return self.__score
    
    @property
    def level(self):
        """Getter untuk level"""
        return self.__level
    
    @property
    def player(self):
        """Getter untuk player object"""
        return self.__player
    
    @property
    def is_transitioning_to_game_over(self):
        """Getter untuk game over transition flag"""
        return self.__is_transitioning_to_game_over
    
    def reset_game_over_flag(self):
        """Reset game over transition flag"""
        self.__is_transitioning_to_game_over = False
    
    def start_game(self):
        """Initialize new game"""
        self.__state = STATE_PLAYING
        self.__score = 0
        self.__level = 1
        self.__enemies_killed = 0
        self.__is_transitioning_to_game_over = False
        
        # Create player di tengah bawah screen
        self.__player = Player(SCREEN_WIDTH // 2 - PLAYER_WIDTH // 2, 
                              SCREEN_HEIGHT - 100)
        
        # Clear semua lists
        self.__enemies.clear()
        self.__powerups.clear()
        self.__explosions.clear()
        
        # Reset timers
        self.__enemy_spawn_timer = 0
        self.__powerup_spawn_timer = 0
    
    def restart_game(self):
        """Restart game setelah game over"""
        self.start_game()
    
    def __spawn_enemy(self):
        """
        Private method untuk spawn enemy
        ENCAPSULATION: Method internal yang tidak diakses dari luar
        """
        # Random position di atas screen
        x = random.randint(0, SCREEN_WIDTH - ENEMY_WIDTH)
        y = -ENEMY_HEIGHT
        
        # Enemy type berdasarkan level (makin tinggi level, makin kuat enemy)
        enemy_type = min(random.randint(1, self.__level), 5)
        
        enemy = Enemy(x, y, enemy_type)
        self.__enemies.append(enemy)
    
    def __spawn_powerup(self):
        """
        Private method untuk spawn power-up
        ENCAPSULATION: Method internal
        """
        # Random position di atas screen
        x = random.randint(0, SCREEN_WIDTH - POWERUP_WIDTH)
        y = -POWERUP_HEIGHT
        
        # Random power-up type
        powerup_types = [POWERUP_HEALTH, POWERUP_WEAPON, POWERUP_SHIELD, POWERUP_SPEED]
        powerup_type = random.choice(powerup_types)
        
        powerup = PowerUp(x, y, powerup_type)
        self.__powerups.append(powerup)
    
    def __check_collisions(self):
        """
        Private method untuk check semua collisions
        ENCAPSULATION: Complex logic tersembunyi dari luar
        """
        if not self.__player or not self.__player.is_alive:
            return
        
        player_rect = self.__player.get_rect()
        
        # Player bullets vs Enemies
        for bullet in self.__player.bullets[:]:
            if not bullet.is_alive:
                continue
            
            bullet_rect = bullet.get_rect()
            
            for enemy in self.__enemies[:]:
                if not enemy.is_alive:
                    continue
                
                if bullet_rect.colliderect(enemy.get_rect()):
                    # Hit enemy
                    bullet.kill()
                    enemy.take_damage(20)
                    
                    if not enemy.is_alive:
                        # Enemy killed
                        self.__score += SCORE_ENEMY_KILL * enemy.enemy_type
                        self.__enemies_killed += 1
                        self.__create_explosion(enemy.x, enemy.y, enemy.enemy_type)
                        
                        # Check level up
                        if self.__enemies_killed >= ENEMIES_PER_LEVEL * self.__level:
                            self.__level_up()
                    
                    break
        
        # Enemy bullets vs Player
        for enemy in self.__enemies:
            if not enemy.is_alive:
                continue
            
            for bullet in enemy.bullets[:]:
                if not bullet.is_alive:
                    continue
                
                if bullet.get_rect().colliderect(player_rect):
                    bullet.kill()
                    self.__player.take_damage(15)  # Dikurangi dari 10 jadi 15 (lebih balance dengan health 200)
                    
                    if not self.__player.is_alive:
                        self.__game_over()
        
        # Player vs Enemies (collision damage)
        for enemy in self.__enemies[:]:
            if not enemy.is_alive:
                continue
            
            if enemy.get_rect().colliderect(player_rect):
                enemy.kill()
                self.__player.take_damage(40)  # Dikurangi dari 30 jadi 40 (balance dengan health 200)
                self.__create_explosion(enemy.x, enemy.y, enemy.enemy_type)
                
                if not self.__player.is_alive:
                    self.__game_over()
        
        # Player vs PowerUps
        for powerup in self.__powerups[:]:
            if not powerup.is_alive:
                continue
            
            if powerup.get_rect().colliderect(player_rect):
                self.__apply_powerup(powerup.powerup_type)
                powerup.kill()
                
                # Play powerup sound
                if self.play_sound_callback:
                    self.play_sound_callback('powerup')
    
    def __apply_powerup(self, powerup_type):
        """
        Private method untuk apply power-up effects
        ENCAPSULATION: Logic tersembunyi
        """
        if powerup_type == POWERUP_HEALTH:
            self.__player.heal(50)  # Ditambah dari 30 jadi 50 (lebih significant healing)
        
        elif powerup_type == POWERUP_WEAPON:
            self.__player.upgrade_weapon()
        
        elif powerup_type == POWERUP_SHIELD:
            self.__player.activate_shield(5000)  # 5 seconds
        
        elif powerup_type == POWERUP_SPEED:
            self.__player.increase_speed()
    
    def __level_up(self):
        """
        Private method untuk level up
        ENCAPSULATION: Logic tersembunyi
        """
        self.__level += 1
        self.__score += SCORE_LEVEL_BONUS
        
        # Spawn beberapa power-ups sebagai reward
        for _ in range(2):
            self.__spawn_powerup()
    
    def __game_over(self):
        """
        Private method untuk game over
        ENCAPSULATION: Logic tersembunyi
        """
        # Set flag untuk trigger animasi GAME OVER di main.py
        self.__is_transitioning_to_game_over = True
    
    def __create_explosion(self, x, y, size):
        """
        Private method untuk create explosion effect
        ENCAPSULATION: Visual effect logic
        """
        explosion = {
            'x': x,
            'y': y,
            'size': size * 10,
            'max_size': size * 30,
            'alpha': 255,
            'color': random.choice([COLOR_RED, COLOR_ORANGE, COLOR_YELLOW])
        }
        self.__explosions.append(explosion)
    
    def __update_explosions(self):
        """
        Private method untuk update explosion animations
        ENCAPSULATION: Animation logic
        """
        for explosion in self.__explosions[:]:
            explosion['size'] += 2
            explosion['alpha'] -= 10
            
            if explosion['alpha'] <= 0 or explosion['size'] >= explosion['max_size']:
                self.__explosions.remove(explosion)
    
    def update(self, keys):
        """
        Public method untuk update game state
        Dipanggil setiap frame saat state = PLAYING
        """
        if self.__state != STATE_PLAYING:
            return
        
        # Update player
        if self.__player and self.__player.is_alive:
            self.__player.update(keys)
        
        # Update enemies
        for enemy in self.__enemies[:]:
            enemy.update()
            if not enemy.is_alive:
                self.__enemies.remove(enemy)
        
        # Update powerups
        for powerup in self.__powerups[:]:
            powerup.update()
            if not powerup.is_alive:
                self.__powerups.remove(powerup)
        
        # Update explosions
        self.__update_explosions()
        
        # Check collisions
        self.__check_collisions()
        
        # Spawn enemies
        self.__enemy_spawn_timer += 1
        spawn_rate = max(ENEMY_SPAWN_RATE - (self.__level * 8), 60)  # Dikurangi lebih lambat, minimal 60 frames (1 detik)
        
        if self.__enemy_spawn_timer >= spawn_rate:
            self.__spawn_enemy()
            self.__enemy_spawn_timer = 0
        
        # Spawn powerups
        self.__powerup_spawn_timer += 1
        if self.__powerup_spawn_timer >= POWERUP_SPAWN_RATE:
            self.__spawn_powerup()
            self.__powerup_spawn_timer = 0
    
    def draw(self, screen):
        """
        Public method untuk draw semua game objects
        Dipanggil setiap frame untuk rendering
        """
        # Draw player
        if self.__player and self.__player.is_alive:
            self.__player.draw(screen)
        
        # Draw enemies
        for enemy in self.__enemies:
            if enemy.is_alive:
                enemy.draw(screen)
        
        # Draw powerups
        for powerup in self.__powerups:
            if powerup.is_alive:
                powerup.draw(screen)
        
        # Draw explosions
        for explosion in self.__explosions:
            if explosion['alpha'] > 0:
                s = pygame.Surface((explosion['size'], explosion['size']))
                s.set_alpha(explosion['alpha'])
                s.fill(explosion['color'])
                screen.blit(s, (explosion['x'] - explosion['size'] // 2, 
                               explosion['y'] - explosion['size'] // 2))