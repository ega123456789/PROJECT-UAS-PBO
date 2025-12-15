"""
CONSTANTS.PY
File ini berisi semua konstanta yang digunakan di game
Memudahkan untuk mengubah nilai tanpa mengubah kode utama
"""

# Screen dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# FPS
FPS = 60

# Colors (RGB format)
COLOR_BLACK = (0, 0, 0)
COLOR_WHITE = (255, 255, 255)
COLOR_RED = (255, 0, 0)
COLOR_GREEN = (0, 255, 0)
COLOR_BLUE = (0, 0, 255)
COLOR_YELLOW = (255, 255, 0)
COLOR_CYAN = (0, 255, 255)
COLOR_MAGENTA = (255, 0, 255)
COLOR_ORANGE = (255, 165, 0)
COLOR_PURPLE = (128, 0, 128)
COLOR_PINK = (255, 192, 203)

# Game states
STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_PAUSED = "paused"
STATE_GAME_OVER = "game_over"

# Player constants
PLAYER_WIDTH = 50
PLAYER_HEIGHT = 40
PLAYER_SPEED = 5
PLAYER_MAX_HEALTH = 200  # Dinaikkan dari 100 jadi 200 (lebih tangguh!)
PLAYER_SHOOT_COOLDOWN = 250  # milliseconds

# Enemy constants
ENEMY_WIDTH = 40
ENEMY_HEIGHT = 35
ENEMY_SPEED = 1.5  # Dikurangi dari 2 jadi 1.5 (lebih lambat)
ENEMY_SHOOT_COOLDOWN = 2500  # Ditambah dari 2000 jadi 2500ms (lebih jarang nembak)

# Bullet constants
BULLET_WIDTH = 5
BULLET_HEIGHT = 15
BULLET_SPEED = 8
ENEMY_BULLET_SPEED = 5

# Power-up constants
POWERUP_WIDTH = 30
POWERUP_HEIGHT = 30
POWERUP_SPEED = 3

# Power-up types
POWERUP_HEALTH = "health"
POWERUP_WEAPON = "weapon"
POWERUP_SHIELD = "shield"
POWERUP_SPEED = "speed"

# Spawn rates (dalam frames)
ENEMY_SPAWN_RATE = 180  # Diperlambat dari 120 jadi 180 (spawn setiap 3 detik @ 60 FPS)
POWERUP_SPAWN_RATE = 450  # Dipercepat dari 600 jadi 450 (spawn setiap 7.5 detik)

# Score values
SCORE_ENEMY_KILL = 10
SCORE_LEVEL_BONUS = 100

# Level progression
ENEMIES_PER_LEVEL = 10  # Bunuh 10 musuh untuk naik level