"""
GAME_OBJECTS.PY
File ini berisi semua class game objects dengan implementasi OOP lengkap:
- ENCAPSULATION: Penggunaan atribut private dan protected
- INHERITANCE: Class turunan dari GameObject
- POLYMORPHISM: Method overriding untuk behavior berbeda
"""

import pygame
import random
from constants import *


class GameObject:
    """
    BASE CLASS untuk semua object di game
    Demonstrasi ENCAPSULATION dengan atribut protected (_) dan private (__)
    """
    
    def __init__(self, x, y, width, height, color):
        """
        Constructor dengan parameter dasar
        
        Args:
            x, y: Posisi object
            width, height: Ukuran object
            color: Warna object (RGB tuple)
        """
        # Protected attributes (bisa diakses oleh child class)
        self._x = x
        self._y = y
        self._width = width
        self._height = height
        self._color = color
        self._is_alive = True
    
    # ENCAPSULATION: Getter methods
    @property
    def x(self):
        """Getter untuk posisi X"""
        return self._x
    
    @property
    def y(self):
        """Getter untuk posisi Y"""
        return self._y
    
    @property
    def width(self):
        """Getter untuk width"""
        return self._width
    
    @property
    def height(self):
        """Getter untuk height"""
        return self._height
    
    @property
    def is_alive(self):
        """Getter untuk status hidup"""
        return self._is_alive
    
    # ENCAPSULATION: Setter methods
    def set_position(self, x, y):
        """Setter untuk mengubah posisi"""
        self._x = x
        self._y = y
    
    def kill(self):
        """Method untuk menandai object mati"""
        self._is_alive = False
    
    def get_rect(self):
        """
        Mendapatkan rectangle untuk collision detection
        Returns pygame.Rect object
        """
        return pygame.Rect(self._x, self._y, self._width, self._height)
    
    def update(self):
        """
        Method update yang akan di-override oleh child class
        POLYMORPHISM: Tiap child class punya behavior berbeda
        """
        pass
    
    def draw(self, screen):
        """
        Method draw yang akan di-override oleh child class
        POLYMORPHISM: Tiap child class gambar diri sendiri berbeda
        """
        pass


class Player(GameObject):
    """
    INHERITANCE: Player mewarisi dari GameObject
    POLYMORPHISM: Override method update() dan draw()
    Represents pesawat pemain
    """
    
    def __init__(self, x, y):
        """Initialize player dengan warna hijau"""
        super().__init__(x, y, PLAYER_WIDTH, PLAYER_HEIGHT, COLOR_GREEN)
        
        # Private attributes (hanya untuk internal class)
        self.__speed = PLAYER_SPEED
        self.__max_health = PLAYER_MAX_HEALTH
        self.__health = self.__max_health
        self.__weapon_level = 1
        self.__shoot_cooldown = 0
        self.__has_shield = False
        self.__shield_timer = 0
        
        # Bullet list untuk player
        self.bullets = []
    
    # ENCAPSULATION: Property untuk akses health dengan validation
    @property
    def health(self):
        """Getter untuk health"""
        return self.__health
    
    @property
    def max_health(self):
        """Getter untuk max health"""
        return self.__max_health
    
    @property
    def weapon_level(self):
        """Getter untuk weapon level"""
        return self.__weapon_level
    
    @property
    def has_shield(self):
        """Getter untuk status shield"""
        return self.__has_shield
    
    def take_damage(self, damage):
        """
        Method untuk menerima damage dengan validation
        Shield mengurangi damage 50%
        """
        if self.__has_shield:
            damage = damage // 2
        
        self.__health -= damage
        if self.__health <= 0:
            self.__health = 0
            self.kill()
    
    def heal(self, amount):
        """Method untuk healing, tidak bisa melebihi max health"""
        self.__health = min(self.__health + amount, self.__max_health)
    
    def upgrade_weapon(self):
        """Upgrade weapon level, maksimal level 5"""
        if self.__weapon_level < 5:
            self.__weapon_level += 1
    
    def activate_shield(self, duration=5000):
        """Aktifkan shield untuk durasi tertentu (milliseconds)"""
        self.__has_shield = True
        self.__shield_timer = pygame.time.get_ticks() + duration
    
    def increase_speed(self):
        """Tingkatkan kecepatan player"""
        self.__speed = min(self.__speed + 1, PLAYER_SPEED + 3)
    
    def shoot(self):
        """
        Method untuk menembak peluru
        Weapon level menentukan jumlah peluru
        """
        current_time = pygame.time.get_ticks()
        
        # Check cooldown
        if current_time - self.__shoot_cooldown < PLAYER_SHOOT_COOLDOWN:
            return
        
        self.__shoot_cooldown = current_time
        
        # Tembak sesuai weapon level
        if self.__weapon_level == 1:
            # Single shot tengah
            bullet = Bullet(self._x + self._width // 2 - 2, self._y, COLOR_YELLOW, True)
            self.bullets.append(bullet)
        
        elif self.__weapon_level == 2:
            # Double shot
            bullet1 = Bullet(self._x + 10, self._y, COLOR_YELLOW, True)
            bullet2 = Bullet(self._x + self._width - 10, self._y, COLOR_YELLOW, True)
            self.bullets.extend([bullet1, bullet2])
        
        elif self.__weapon_level == 3:
            # Triple shot
            bullet1 = Bullet(self._x + 10, self._y, COLOR_YELLOW, True)
            bullet2 = Bullet(self._x + self._width // 2 - 2, self._y, COLOR_YELLOW, True)
            bullet3 = Bullet(self._x + self._width - 10, self._y, COLOR_YELLOW, True)
            self.bullets.extend([bullet1, bullet2, bullet3])
        
        elif self.__weapon_level >= 4:
            # Quad shot dengan spread
            for i in range(4):
                offset = -15 + i * 10
                bullet = Bullet(self._x + self._width // 2 + offset, self._y, COLOR_CYAN, True)
                self.bullets.append(bullet)
    
    def update(self, keys):
        """
        POLYMORPHISM: Override update dari GameObject
        Update posisi berdasarkan input keyboard
        """
        # Movement dengan WASD atau Arrow keys
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self._x -= self.__speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self._x += self.__speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self._y -= self.__speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self._y += self.__speed
        
        # Batasi movement di screen
        self._x = max(0, min(self._x, SCREEN_WIDTH - self._width))
        self._y = max(0, min(self._y, SCREEN_HEIGHT - self._height))
        
        # Update shield timer
        if self.__has_shield and pygame.time.get_ticks() > self.__shield_timer:
            self.__has_shield = False
        
        # Update bullets
        for bullet in self.bullets[:]:
            bullet.update()
            if not bullet.is_alive:
                self.bullets.remove(bullet)
    
    def draw(self, screen):
        """
        POLYMORPHISM: Override draw dari GameObject
        Gambar player dengan bentuk pesawat
        """
        # Shield effect
        if self.__has_shield:
            pygame.draw.circle(screen, COLOR_CYAN, 
                             (int(self._x + self._width // 2), 
                              int(self._y + self._height // 2)), 
                             self._width // 2 + 10, 2)
        
        # Body pesawat (segitiga)
        points = [
            (self._x + self._width // 2, self._y),  # Nose
            (self._x, self._y + self._height),       # Left wing
            (self._x + self._width, self._y + self._height)  # Right wing
        ]
        pygame.draw.polygon(screen, self._color, points)
        
        # Cockpit
        pygame.draw.circle(screen, COLOR_CYAN, 
                          (int(self._x + self._width // 2), 
                           int(self._y + self._height // 2)), 8)
        
        # Weapon level indicators (lines on wings)
        for i in range(self.__weapon_level):
            pygame.draw.line(screen, COLOR_YELLOW,
                           (self._x + 5, self._y + self._height - 5 - i * 5),
                           (self._x + 15, self._y + self._height - 5 - i * 5), 2)
        
        # Draw bullets
        for bullet in self.bullets:
            bullet.draw(screen)


class Enemy(GameObject):
    """
    INHERITANCE: Enemy mewarisi dari GameObject
    POLYMORPHISM: Override method update() dan draw()
    Represents musuh alien
    """
    
    def __init__(self, x, y, enemy_type=1):
        """
        Initialize enemy dengan tipe berbeda
        enemy_type menentukan warna, health, dan behavior
        """
        super().__init__(x, y, ENEMY_WIDTH, ENEMY_HEIGHT, COLOR_RED)
        
        self.__enemy_type = enemy_type
        self.__speed = ENEMY_SPEED + (enemy_type - 1) * 0.5
        self.__shoot_timer = pygame.time.get_ticks() + random.randint(1000, 3000)
        
        # Health berdasarkan tipe
        self.__health = enemy_type * 20
        self.__max_health = self.__health
        
        # Warna berdasarkan tipe
        colors = [COLOR_RED, COLOR_ORANGE, COLOR_PURPLE, COLOR_MAGENTA, COLOR_PINK]
        self._color = colors[min(enemy_type - 1, len(colors) - 1)]
        
        # Movement pattern
        self.__move_direction = random.choice([-1, 1])
        self.__move_counter = 0
        
        self.bullets = []
    
    @property
    def enemy_type(self):
        """Getter untuk enemy type"""
        return self.__enemy_type
    
    def take_damage(self, damage):
        """Enemy menerima damage"""
        self.__health -= damage
        if self.__health <= 0:
            self.kill()
    
    def shoot(self):
        """Enemy menembak ke arah bawah"""
        bullet = Bullet(self._x + self._width // 2 - 2, 
                       self._y + self._height, 
                       self._color, 
                       False)
        self.bullets.append(bullet)
    
    def update(self):
        """
        POLYMORPHISM: Override update dari GameObject
        Enemy bergerak turun dan ke samping dengan pattern
        """
        # Gerak turun
        self._y += self.__speed
        
        # Gerak zigzag
        self.__move_counter += 1
        if self.__move_counter % 30 == 0:
            self.__move_direction *= -1
        
        self._x += self.__move_direction * 2
        
        # Batasi movement horizontal
        if self._x <= 0 or self._x >= SCREEN_WIDTH - self._width:
            self.__move_direction *= -1
        
        # Kill jika keluar screen (tapi TIDAK damage player)
        if self._y > SCREEN_HEIGHT:
            self.kill()
        
        # Random shooting
        current_time = pygame.time.get_ticks()
        if current_time > self.__shoot_timer:
            self.shoot()
            self.__shoot_timer = current_time + random.randint(2000, 4000)  # Lebih jarang nembak
        
        # Update bullets
        for bullet in self.bullets[:]:
            bullet.update()
            if not bullet.is_alive:
                self.bullets.remove(bullet)
    
    def draw(self, screen):
        """
        POLYMORPHISM: Override draw dari GameObject
        Gambar enemy dengan bentuk alien
        """
        # Body (oval)
        pygame.draw.ellipse(screen, self._color, 
                           (self._x, self._y, self._width, self._height))
        
        # Eyes
        eye_size = 6
        pygame.draw.circle(screen, COLOR_BLACK,
                          (int(self._x + self._width // 3), 
                           int(self._y + self._height // 3)), eye_size)
        pygame.draw.circle(screen, COLOR_BLACK,
                          (int(self._x + 2 * self._width // 3), 
                           int(self._y + self._height // 3)), eye_size)
        
        # Antennae (for higher level enemies)
        if self.__enemy_type >= 2:
            pygame.draw.line(screen, self._color,
                           (self._x + self._width // 4, self._y),
                           (self._x + self._width // 4 - 5, self._y - 10), 2)
            pygame.draw.line(screen, self._color,
                           (self._x + 3 * self._width // 4, self._y),
                           (self._x + 3 * self._width // 4 + 5, self._y - 10), 2)
        
        # Health bar (for stronger enemies)
        if self.__enemy_type >= 2:
            health_ratio = self.__health / self.__max_health
            bar_width = self._width
            bar_height = 4
            
            pygame.draw.rect(screen, COLOR_RED,
                           (self._x, self._y - 8, bar_width, bar_height))
            pygame.draw.rect(screen, COLOR_GREEN,
                           (self._x, self._y - 8, int(bar_width * health_ratio), bar_height))
        
        # Draw bullets
        for bullet in self.bullets:
            bullet.draw(screen)


class Bullet(GameObject):
    """
    INHERITANCE: Bullet mewarisi dari GameObject
    POLYMORPHISM: Override method update() dan draw()
    Represents peluru
    """
    
    def __init__(self, x, y, color, is_player_bullet):
        """
        Initialize bullet
        
        Args:
            is_player_bullet: True jika peluru dari player, False jika dari enemy
        """
        super().__init__(x, y, BULLET_WIDTH, BULLET_HEIGHT, color)
        self.__is_player_bullet = is_player_bullet
        
        # Speed berbeda untuk player dan enemy bullets
        if is_player_bullet:
            self.__speed = -BULLET_SPEED  # Negatif = ke atas
        else:
            self.__speed = ENEMY_BULLET_SPEED  # Positif = ke bawah
    
    @property
    def is_player_bullet(self):
        """Getter untuk tipe bullet"""
        return self.__is_player_bullet
    
    def update(self):
        """
        POLYMORPHISM: Override update dari GameObject
        Peluru bergerak vertikal
        """
        self._y += self.__speed
        
        # Kill jika keluar screen
        if self._y < 0 or self._y > SCREEN_HEIGHT:
            self.kill()
    
    def draw(self, screen):
        """
        POLYMORPHISM: Override draw dari GameObject
        Gambar peluru sebagai rectangle dengan efek glow
        """
        # Main bullet
        pygame.draw.rect(screen, self._color, 
                        (self._x, self._y, self._width, self._height))
        
        # Glow effect
        glow_color = tuple(min(c + 100, 255) for c in self._color)
        pygame.draw.rect(screen, glow_color,
                        (self._x - 1, self._y - 1, self._width + 2, self._height + 2), 1)


class PowerUp(GameObject):
    """
    INHERITANCE: PowerUp mewarisi dari GameObject
    POLYMORPHISM: Override method update() dan draw()
    Represents power-up items
    """
    
    def __init__(self, x, y, powerup_type):
        """
        Initialize power-up dengan tipe tertentu
        
        Args:
            powerup_type: Tipe power-up (health, weapon, shield, speed)
        """
        # Warna berdasarkan tipe
        color_map = {
            POWERUP_HEALTH: COLOR_GREEN,
            POWERUP_WEAPON: COLOR_YELLOW,
            POWERUP_SHIELD: COLOR_CYAN,
            POWERUP_SPEED: COLOR_MAGENTA
        }
        
        color = color_map.get(powerup_type, COLOR_WHITE)
        super().__init__(x, y, POWERUP_WIDTH, POWERUP_HEIGHT, color)
        
        self.__powerup_type = powerup_type
        self.__speed = POWERUP_SPEED
        self.__rotation = 0  # Untuk efek rotasi
    
    @property
    def powerup_type(self):
        """Getter untuk tipe power-up"""
        return self.__powerup_type
    
    def update(self):
        """
        POLYMORPHISM: Override update dari GameObject
        Power-up bergerak turun dengan rotasi
        """
        self._y += self.__speed
        self.__rotation += 5  # Rotasi untuk efek visual
        
        if self.__rotation >= 360:
            self.__rotation = 0
        
        # Kill jika keluar screen
        if self._y > SCREEN_HEIGHT:
            self.kill()
    
    def draw(self, screen):
        """
        POLYMORPHISM: Override draw dari GameObject
        Gambar power-up dengan simbol sesuai tipe
        """
        # Draw rotating square
        center_x = self._x + self._width // 2
        center_y = self._y + self._height // 2
        
        # Outer glow
        pygame.draw.circle(screen, self._color, 
                          (int(center_x), int(center_y)), 
                          self._width // 2 + 5, 2)
        
        # Main circle
        pygame.draw.circle(screen, self._color, 
                          (int(center_x), int(center_y)), 
                          self._width // 2)
        
        # Symbol based on type
        if self.__powerup_type == POWERUP_HEALTH:
            # Plus sign
            pygame.draw.line(screen, COLOR_WHITE,
                           (center_x - 8, center_y),
                           (center_x + 8, center_y), 3)
            pygame.draw.line(screen, COLOR_WHITE,
                           (center_x, center_y - 8),
                           (center_x, center_y + 8), 3)
        
        elif self.__powerup_type == POWERUP_WEAPON:
            # Up arrow
            points = [
                (center_x, center_y - 8),
                (center_x - 6, center_y + 4),
                (center_x + 6, center_y + 4)
            ]
            pygame.draw.polygon(screen, COLOR_WHITE, points)
        
        elif self.__powerup_type == POWERUP_SHIELD:
            # Shield shape
            pygame.draw.circle(screen, COLOR_WHITE,
                             (int(center_x), int(center_y)), 8, 2)
        
        elif self.__powerup_type == POWERUP_SPEED:
            # Lightning bolt (simplified)
            pygame.draw.line(screen, COLOR_WHITE,
                           (center_x - 4, center_y - 6),
                           (center_x + 2, center_y), 2)
            pygame.draw.line(screen, COLOR_WHITE,
                           (center_x + 2, center_y),
                           (center_x - 4, center_y + 6), 2)