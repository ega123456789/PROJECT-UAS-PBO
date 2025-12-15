"""
PETUALANGAN LUAR ANGKASA: INVASI ALIEN
Game Space Shooter dengan implementasi OOP lengkap

Cara bermain:
- Arrow Keys / WASD: Gerakkan pesawat
- SPASI: Tembak
- ESC: Jeda/Menu

Dibuat oleh: [Nama Kamu]
Prodi: D4 Manajemen Informatika 2024
"""

import pygame
import sys
from game_objects import Player, Enemy, PowerUp, Bullet
from game_manager import GameManager
from constants import *

class Game:
    """
    Class utama game yang mengelola game loop dan rendering
    Ini adalah entry point dari aplikasi
    """
    
    def __init__(self):
        """Inisialisasi pygame dan komponen game"""
        pygame.init()
        pygame.mixer.init()  # Initialize sound mixer
        
        # Setup window
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Petualangan Luar Angkasa: Invasi Alien")
        
        # Setup clock untuk FPS
        self.clock = pygame.time.Clock()
        
        # Game manager untuk mengelola state game
        self.game_manager = GameManager()
        
        # Set sound callback agar GameManager bisa play sounds
        self.game_manager.play_sound_callback = self._play_sound
        
        # Font untuk text
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
        self.font_gameover = pygame.font.Font(None, 120)
        self.font_tiny = pygame.font.Font(None, 28)
        
        # Background stars untuk efek parallax
        self.stars = self._create_stars()
        
        # Game over animation
        self.game_over_timer = 0
        self.show_game_over_text = False
        self.game_over_screen_timer = 0
        
        # Leaderboard
        self.high_scores = self._load_high_scores()
        self.current_score_saved = False
        
        # Load sounds and images
        self._load_assets()
        
    def _load_assets(self):
        """Load sound effects dan images (optional - tidak error jika tidak ada)"""
        import os
        
        # Sound effects dictionary
        self.sounds = {
            'shoot': None,
            'explosion': None,
            'powerup': None,
            'hit': None,
            'game_over': None
        }
        
        # Try to load sounds (optional)
        sound_paths = {
            'shoot': 'assets/sounds/shoot.wav',
            'explosion': 'assets/sounds/explosion.wav',
            'powerup': 'assets/sounds/powerup.wav',
            'hit': 'assets/sounds/hit.wav',
            'game_over': 'assets/sounds/game_over.wav'
        }
        
        for sound_name, path in sound_paths.items():
            try:
                if os.path.exists(path):
                    self.sounds[sound_name] = pygame.mixer.Sound(path)
                    print(f"✅ Loaded sound: {sound_name}")
            except Exception as e:
                print(f"⚠️ Could not load {sound_name}: {e}")
        
        # Try to load background music (optional)
        try:
            if os.path.exists('assets/sounds/background.mp3'):
                pygame.mixer.music.load('assets/sounds/background.mp3')
                pygame.mixer.music.set_volume(0.3)  # 30% volume
                pygame.mixer.music.play(-1)  # Loop forever
                print("✅ Loaded background music")
        except Exception as e:
            print(f"⚠️ Could not load background music: {e}")
        
        # Try to load game over background image (optional)
        self.game_over_bg = None
        try:
            if os.path.exists('assets/images/game_over_bg.png'):
                self.game_over_bg = pygame.image.load('assets/images/game_over_bg.png')
                self.game_over_bg = pygame.transform.scale(self.game_over_bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
                print("✅ Loaded game over background image")
        except Exception as e:
            print(f"⚠️ Could not load game over image: {e}")
    
    def _play_sound(self, sound_name):
        """Play sound effect if available"""
        if self.sounds.get(sound_name):
            self.sounds[sound_name].play()
    
    def _create_stars(self):
        """Membuat bintang-bintang background"""
        import random
        stars = []
        for _ in range(100):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            speed = random.uniform(0.5, 2)
            size = random.randint(1, 3)
            stars.append([x, y, speed, size])
        return stars
    
    def _load_high_scores(self):
        """Load high scores dari file"""
        import json
        import os
        
        try:
            if os.path.exists('high_scores.json'):
                with open('high_scores.json', 'r') as f:
                    scores = json.load(f)
                    # Pastikan ada 5 skor (isi dengan 0 jika kurang)
                    while len(scores) < 5:
                        scores.append({'score': 0, 'level': 0})
                    return scores[:5]  # Ambil top 5 saja
        except:
            pass
        
        # Default high scores jika file tidak ada atau error
        return [
            {'score': 0, 'level': 0},
            {'score': 0, 'level': 0},
            {'score': 0, 'level': 0},
            {'score': 0, 'level': 0},
            {'score': 0, 'level': 0}
        ]
    
    def _save_high_scores(self):
        """Save high scores ke file"""
        import json
        
        try:
            with open('high_scores.json', 'w') as f:
                json.dump(self.high_scores, f)
        except:
            print("Failed to save high scores")
    
    def _update_high_scores(self, score, level):
        """Update high scores dengan skor baru"""
        new_entry = {'score': score, 'level': level}
        
        # Tambahkan skor baru
        self.high_scores.append(new_entry)
        
        # Sort berdasarkan skor (tertinggi dulu)
        self.high_scores.sort(key=lambda x: x['score'], reverse=True)
        
        # Ambil top 5 saja
        self.high_scores = self.high_scores[:5]
        
        # Save ke file
        self._save_high_scores()
        
        # Return posisi (rank) dari skor baru (1-5, atau None jika tidak masuk top 5)
        for i, entry in enumerate(self.high_scores):
            if entry['score'] == score and entry['level'] == level:
                return i + 1
        return None
    
    def _update_stars(self):
        """Update posisi bintang (efek parallax)"""
        for star in self.stars:
            star[1] += star[2]
            if star[1] > SCREEN_HEIGHT:
                star[1] = 0
                star[0] = pygame.time.get_ticks() % SCREEN_WIDTH
    
    def _draw_stars(self):
        """Gambar bintang di background"""
        for star in self.stars:
            brightness = int(255 * (star[3] / 3))
            color = (brightness, brightness, brightness)
            pygame.draw.circle(self.screen, color, (int(star[0]), int(star[1])), star[3])
    
    def _draw_menu(self):
        """Gambar menu utama"""
        # Background gradient effect
        for i in range(SCREEN_HEIGHT):
            color_value = int(20 + (i / SCREEN_HEIGHT) * 30)
            pygame.draw.line(self.screen, (color_value, 0, color_value * 2), 
                           (0, i), (SCREEN_WIDTH, i))
        
        self._draw_stars()
        
        # Title
        title = self.font_large.render("PETUALANGAN LUAR ANGKASA", True, COLOR_YELLOW)
        subtitle = self.font_medium.render("Invasi Alien", True, COLOR_CYAN)
        
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 220))
        
        self.screen.blit(title, title_rect)
        self.screen.blit(subtitle, subtitle_rect)
        
        # Menu options
        start_text = self.font_medium.render("Tekan SPASI untuk Mulai", True, COLOR_GREEN)
        quit_text = self.font_small.render("Tekan ESC untuk Keluar", True, COLOR_WHITE)
        
        # Blinking effect untuk start text
        if pygame.time.get_ticks() % 1000 < 500:
            start_rect = start_text.get_rect(center=(SCREEN_WIDTH // 2, 350))
            self.screen.blit(start_text, start_rect)
        
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2, 450))
        self.screen.blit(quit_text, quit_rect)
        
        # Instructions
        instructions = [
            "Kontrol:",
            "Arrow Keys / WASD - Gerak",
            "SPASI - Tembak",
            "Kumpulkan power-up untuk upgrade!"
        ]
        
        y_pos = 520
        for instruction in instructions:
            inst_text = self.font_small.render(instruction, True, COLOR_WHITE)
            inst_rect = inst_text.get_rect(center=(SCREEN_WIDTH // 2, y_pos))
            self.screen.blit(inst_text, inst_rect)
            y_pos += 35
    
    def _draw_game(self):
        """Gambar semua elemen game saat bermain"""
        # Background
        self.screen.fill(COLOR_BLACK)
        self._update_stars()
        self._draw_stars()
        
        # Draw all game objects
        self.game_manager.draw(self.screen)
        
        # Draw HUD (Health, Score, Level)
        self._draw_hud()
        
        # Draw GAME OVER text saat player mati (sebelum pindah ke screen game over)
        if self.show_game_over_text:
            self._draw_game_over_overlay()
    
    def _draw_hud(self):
        """Gambar HUD (Heads-Up Display)"""
        player = self.game_manager.player
        
        # Health bar
        health_text = self.font_small.render("NYAWA", True, COLOR_WHITE)
        self.screen.blit(health_text, (20, 20))
        
        # Health bar background
        pygame.draw.rect(self.screen, COLOR_RED, (20, 55, 200, 25))
        # Health bar foreground
        health_width = int(200 * (player.health / player.max_health))
        pygame.draw.rect(self.screen, COLOR_GREEN, (20, 55, health_width, 25))
        # Health bar border
        pygame.draw.rect(self.screen, COLOR_WHITE, (20, 55, 200, 25), 2)
        
        # Score
        score_text = self.font_small.render(f"SKOR: {self.game_manager.score}", 
                                           True, COLOR_YELLOW)
        score_rect = score_text.get_rect(topright=(SCREEN_WIDTH - 20, 20))
        self.screen.blit(score_text, score_rect)
        
        # Level
        level_text = self.font_small.render(f"TINGKAT: {self.game_manager.level}", 
                                           True, COLOR_CYAN)
        level_rect = level_text.get_rect(topright=(SCREEN_WIDTH - 20, 60))
        self.screen.blit(level_text, level_rect)
        
        # Weapon info
        weapon_text = self.font_small.render(f"SENJATA: {player.weapon_level}", 
                                            True, COLOR_MAGENTA)
        self.screen.blit(weapon_text, (20, 100))
    
    def _draw_pause(self):
        """Gambar menu pause"""
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(COLOR_BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Pause text
        pause_text = self.font_large.render("JEDA", True, COLOR_YELLOW)
        pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(pause_text, pause_rect)
        
        # Instructions
        resume_text = self.font_small.render("Tekan ESC untuk Lanjut", True, COLOR_WHITE)
        menu_text = self.font_small.render("Tekan M untuk Menu", True, COLOR_WHITE)
        
        resume_rect = resume_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30))
        menu_rect = menu_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70))
        
        self.screen.blit(resume_text, resume_rect)
        self.screen.blit(menu_text, menu_rect)
    
    def _draw_game_over_overlay(self):
        """Gambar overlay GAME OVER yang dramatis (muncul saat player mati)"""
        # Hitung waktu sejak game over
        elapsed_time = pygame.time.get_ticks() - self.game_over_timer
        
        # Semi-transparent red overlay dengan fade-in
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay_alpha = min(180, elapsed_time * 0.3)
        overlay.set_alpha(int(overlay_alpha))
        overlay.fill((120, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        # Text fade-in effect
        text_alpha = min(255, elapsed_time * 0.4)
        
        # Pulse effect (text bergerak naik-turun sedikit)
        import math
        pulse = math.sin(elapsed_time * 0.005) * 10
        
        # Shadow effect
        shadow_text = self.font_gameover.render("GAME OVER", True, COLOR_BLACK)
        shadow_rect = shadow_text.get_rect(center=(SCREEN_WIDTH // 2 + 5, SCREEN_HEIGHT // 2 + 5 + pulse))
        shadow_surface = pygame.Surface(shadow_rect.size, pygame.SRCALPHA)
        shadow_surface.blit(shadow_text, (0, 0))
        shadow_surface.set_alpha(int(text_alpha * 0.7))
        self.screen.blit(shadow_surface, shadow_rect)
        
        # Main text dengan glow effect
        game_over_text = self.font_gameover.render("GAME OVER", True, COLOR_RED)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + pulse))
        game_over_surface = pygame.Surface(game_over_rect.size, pygame.SRCALPHA)
        game_over_surface.blit(game_over_text, (0, 0))
        game_over_surface.set_alpha(int(text_alpha))
        self.screen.blit(game_over_surface, game_over_rect)
        
        # Tambahan text di bawah setelah 1.5 detik
        if elapsed_time > 1500:
            sub_alpha = min(255, (elapsed_time - 1500) * 0.5)
            
            # Cek apakah player punya health = 0 atau alasan lain
            if self.game_manager.player and self.game_manager.player.health <= 0:
                sub_text = self.font_medium.render("Nyawa Habis!", True, COLOR_WHITE)
            else:
                sub_text = self.font_medium.render("Kamu Kalah!", True, COLOR_WHITE)
            
            sub_rect = sub_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100))
            sub_surface = pygame.Surface(sub_rect.size, pygame.SRCALPHA)
            sub_surface.blit(sub_text, (0, 0))
            sub_surface.set_alpha(int(sub_alpha))
            self.screen.blit(sub_surface, sub_rect)
    
    def _draw_game_over(self):
        """Gambar screen game over"""
        # Background - gunakan image jika ada, atau gradient
        if self.game_over_bg:
            # Gunakan custom background image
            self.screen.blit(self.game_over_bg, (0, 0))
            # Tambah dark overlay untuk readability
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(100)
            overlay.fill(COLOR_BLACK)
            self.screen.blit(overlay, (0, 0))
        else:
            # Fallback: Dramatic gradient background
            for i in range(SCREEN_HEIGHT):
                # Dark red to black gradient
                red_value = int(50 - (i / SCREEN_HEIGHT) * 50)
                color = (red_value, 0, red_value // 2)
                pygame.draw.line(self.screen, color, (0, i), (SCREEN_WIDTH, i))
        
        self._draw_stars()
        
        # Save score jika belum
        if not self.current_score_saved:
            rank = self._update_high_scores(self.game_manager.score, self.game_manager.level)
            self.current_score_saved = True
            self.current_rank = rank
            self.game_over_screen_timer = pygame.time.get_ticks()  # Start timer saat masuk screen
            
            # Play game over sound
            self._play_sound('game_over')
        
        # Hitung waktu sejak masuk screen game over
        time_on_screen = pygame.time.get_ticks() - self.game_over_screen_timer
        
        # Game Over text dengan shadow effect untuk readability
        shadow_text = self.font_large.render("PERMAINAN BERAKHIR", True, COLOR_BLACK)
        shadow_rect = shadow_text.get_rect(center=(SCREEN_WIDTH // 2 + 3, 80 + 3))
        self.screen.blit(shadow_text, shadow_rect)
        
        game_over_text = self.font_large.render("PERMAINAN BERAKHIR", True, COLOR_RED)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, 80))
        self.screen.blit(game_over_text, game_over_rect)
        
        # Current score section (LEFT SIDE)
        current_x = 100
        
        # Current Score Header
        current_header = self.font_medium.render("SKOR KAMU:", True, COLOR_YELLOW)
        self.screen.blit(current_header, (current_x, 160))
        
        # Score
        score_text = self.font_medium.render(f"{self.game_manager.score}", True, COLOR_CYAN)
        self.screen.blit(score_text, (current_x, 210))
        
        # Level
        level_text = self.font_small.render(f"Tingkat: {self.game_manager.level}", True, COLOR_WHITE)
        self.screen.blit(level_text, (current_x, 260))
        
        # Rank (jika masuk top 5)
        if hasattr(self, 'current_rank') and self.current_rank:
            if self.current_rank == 1:
                rank_color = COLOR_YELLOW
                rank_text = "🏆 REKOR BARU! #1"
            elif self.current_rank <= 3:
                rank_color = COLOR_ORANGE
                rank_text = f"🥇 Top #{self.current_rank}!"
            else:
                rank_color = COLOR_GREEN
                rank_text = f"⭐ Top #{self.current_rank}"
            
            rank_surface = self.font_small.render(rank_text, True, rank_color)
            self.screen.blit(rank_surface, (current_x, 300))
        
        # HIGH SCORES LEADERBOARD (RIGHT SIDE)
        leaderboard_x = 450
        
        # Leaderboard Header
        leader_header = self.font_medium.render("PAPAN SKOR:", True, COLOR_YELLOW)
        self.screen.blit(leader_header, (leaderboard_x, 160))
        
        # Draw line
        pygame.draw.line(self.screen, COLOR_WHITE, 
                        (leaderboard_x, 205), (leaderboard_x + 300, 205), 2)
        
        # Draw top 5 scores
        y_pos = 220
        for i, entry in enumerate(self.high_scores):
            rank_num = i + 1
            
            # Medal/Trophy icons
            if rank_num == 1:
                medal = "🏆"
                color = COLOR_YELLOW
            elif rank_num == 2:
                medal = "🥈"
                color = (192, 192, 192)  # Silver
            elif rank_num == 3:
                medal = "🥉"
                color = (205, 127, 50)   # Bronze
            else:
                medal = f"{rank_num}."
                color = COLOR_WHITE
            
            # Rank number/medal
            rank_text = self.font_small.render(medal, True, color)
            self.screen.blit(rank_text, (leaderboard_x, y_pos))
            
            # Score
            if entry['score'] > 0:
                score_display = self.font_small.render(f"{entry['score']}", True, color)
                self.screen.blit(score_display, (leaderboard_x + 50, y_pos))
                
                # Level
                level_display = self.font_tiny.render(f"(Lv.{entry['level']})", True, COLOR_CYAN)
                self.screen.blit(level_display, (leaderboard_x + 180, y_pos + 5))
            else:
                empty_text = self.font_tiny.render("---", True, (100, 100, 100))
                self.screen.blit(empty_text, (leaderboard_x + 50, y_pos + 5))
            
            y_pos += 50
        
        # Bottom line
        pygame.draw.line(self.screen, COLOR_WHITE, 
                        (leaderboard_x, y_pos - 10), (leaderboard_x + 300, y_pos - 10), 2)
        
        # Options at bottom - dengan delay agar tidak langsung bisa tekan
        if time_on_screen > 2000:  # Tunggu 2 detik dulu sebelum bisa restart
            restart_text = self.font_small.render("Tekan SPASI untuk Mulai Lagi", True, COLOR_GREEN)
            menu_text = self.font_small.render("Tekan ESC untuk Menu", True, COLOR_WHITE)
        else:
            # Tampilkan countdown atau pesan tunggu
            wait_seconds = 2 - (time_on_screen // 1000)
            wait_text = self.font_small.render(f"Tunggu {wait_seconds + 1} detik...", True, (150, 150, 150))
            restart_text = self.font_small.render("Tekan SPASI untuk Mulai Lagi", True, (80, 80, 80))
            menu_text = self.font_small.render("Tekan ESC untuk Menu", True, (80, 80, 80))
            
            wait_rect = wait_text.get_rect(center=(SCREEN_WIDTH // 2, 490))
            self.screen.blit(wait_text, wait_rect)
        
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, 520))
        menu_rect = menu_text.get_rect(center=(SCREEN_WIDTH // 2, 560))
        
        self.screen.blit(restart_text, restart_rect)
        self.screen.blit(menu_text, menu_rect)
    
    def handle_events(self):
        """Handle semua input dari user"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                # Menu state
                if self.game_manager.state == STATE_MENU:
                    if event.key == pygame.K_SPACE:
                        self.game_manager.start_game()
                        self.show_game_over_text = False
                        self.current_score_saved = False
                    elif event.key == pygame.K_ESCAPE:
                        return False
                
                # Playing state
                elif self.game_manager.state == STATE_PLAYING:
                    if event.key == pygame.K_ESCAPE:
                        self.game_manager.state = STATE_PAUSED
                    elif event.key == pygame.K_SPACE:
                        self.game_manager.player.shoot()
                        self._play_sound('shoot')  # Play shoot sound
                
                # Paused state
                elif self.game_manager.state == STATE_PAUSED:
                    if event.key == pygame.K_ESCAPE:
                        self.game_manager.state = STATE_PLAYING
                    elif event.key == pygame.K_m:
                        self.game_manager.state = STATE_MENU
                
                # Game over state
                elif self.game_manager.state == STATE_GAME_OVER:
                    # Cek apakah sudah lewat 2 detik sejak masuk game over screen
                    time_on_screen = pygame.time.get_ticks() - self.game_over_screen_timer
                    
                    if time_on_screen > 2000:  # Baru bisa restart setelah 2 detik
                        if event.key == pygame.K_SPACE:
                            self.game_manager.restart_game()
                            self.show_game_over_text = False
                            self.current_score_saved = False
                        elif event.key == pygame.K_ESCAPE:
                            self.game_manager.state = STATE_MENU
                            self.show_game_over_text = False
                            self.current_score_saved = False
        
        return True
    
    def update(self):
        """Update logic game"""
        if self.game_manager.state == STATE_PLAYING:
            # Get keyboard input untuk movement
            keys = pygame.key.get_pressed()
            
            # Update game manager
            self.game_manager.update(keys)
            
            # Cek apakah game manager trigger game over
            if self.game_manager.is_transitioning_to_game_over:
                print("DEBUG: Game Over Triggered!")  # Debug print
                self.show_game_over_text = True
                self.game_over_timer = pygame.time.get_ticks()
                self.game_manager.reset_game_over_flag()
        
        # Setelah 4 detik menampilkan GAME OVER, pindah ke screen game over
        if self.show_game_over_text:
            if pygame.time.get_ticks() - self.game_over_timer > 4000:
                print("DEBUG: Transitioning to game over screen")  # Debug print
                self.show_game_over_text = False
                self.game_manager.state = STATE_GAME_OVER
    
    def draw(self):
        """Render semua elemen ke screen"""
        if self.game_manager.state == STATE_MENU:
            self._draw_menu()
        elif self.game_manager.state == STATE_PLAYING:
            self._draw_game()
        elif self.game_manager.state == STATE_PAUSED:
            self._draw_game()
            self._draw_pause()
        elif self.game_manager.state == STATE_GAME_OVER:
            self._draw_game_over()
        
        pygame.display.flip()
    
    def run(self):
        """Main game loop"""
        running = True
        
        while running:
            # Handle events
            running = self.handle_events()
            
            # Update
            self.update()
            
            # Draw
            self.draw()
            
            # Maintain FPS
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()


# Entry point
if __name__ == "__main__":
    game = Game()
    game.run()