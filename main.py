"""
Space Dodge Game v3.0 - EPIC EDITION for ESP32
Features: Boss Battle, Slow-Motion Powerup, Victory Ending!
"""

from machine import Pin, I2C
import ssd1306
import time
import random

# Initialize I2C for OLED Display
i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=400000)
oled = ssd1306.SSD1306_I2C(128, 32, i2c)

# Initialize buttons
button_up = Pin(13, Pin.IN, Pin.PULL_UP)
button_down = Pin(12, Pin.IN, Pin.PULL_UP)

# Game variables
ship_y = 12
ship_x = 10
stars = []
hearts = []
slow_powerups = []
boss_projectiles = []
lives = 3
score = 0
high_score = 0
game_over = False
victory = False
star_speed = 3
invincible_timer = 0
slow_motion_timer = 0

# Boss variables
boss_active = False
boss_y = 12
boss_health = 45  # 3 phases x 15 health each - SHORTER fight
boss_max_health = 45
boss_phase = 1  # Current phase (1, 2, or 3)
boss_last_phase = 1  # Track last announced phase
boss_direction = 1
boss_shoot_timer = 0

# Game settings
MAX_STARS = 4
HEART_SPAWN_CHANCE = 150
SLOW_SPAWN_CHANCE = 250
INVINCIBLE_FRAMES = 60
SLOW_MOTION_DURATION = 120  # 4 seconds at 30fps - longer duration!
BOSS_TRIGGER_SCORE = 5000  # 500 displayed score


def draw_ship(x, y, invincible=False):
    """Draw player spaceship"""
    if invincible and (invincible_timer // 5) % 2 == 0:
        return
    oled.fill_rect(x, y + 1, 2, 3, 1)
    oled.pixel(x + 2, y + 2, 1)
    oled.pixel(x - 1, y, 1)
    oled.pixel(x - 1, y + 4, 1)


def draw_boss(y):
    """Draw boss ship - big and menacing!"""
    x = 110
    # Main body (larger)
    oled.fill_rect(x, y + 3, 8, 6, 1)
    # Wings
    oled.fill_rect(x - 2, y + 2, 2, 2, 1)
    oled.fill_rect(x - 2, y + 8, 2, 2, 1)
    # Cockpit
    oled.fill_rect(x + 8, y + 5, 2, 2, 1)
    # Details
    oled.pixel(x + 2, y + 5, 0)
    oled.pixel(x + 5, y + 5, 0)


def draw_boss_projectile(x, y):
    """Draw boss projectile - dangerous looking!"""
    oled.fill_rect(x, y, 3, 2, 1)
    oled.pixel(x - 1, y, 1)
    oled.pixel(x - 1, y + 1, 1)


def draw_star(x, y):
    """Draw asteroid"""
    oled.pixel(x, y, 1)
    oled.pixel(x - 1, y, 1)
    oled.pixel(x + 1, y, 1)
    oled.pixel(x, y - 1, 1)
    oled.pixel(x, y + 1, 1)


def draw_heart(x, y):
    """Draw collectible heart"""
    oled.pixel(x - 1, y, 1)
    oled.pixel(x + 1, y, 1)
    oled.pixel(x - 1, y + 1, 1)
    oled.pixel(x, y + 1, 1)
    oled.pixel(x + 1, y + 1, 1)
    oled.pixel(x, y + 2, 1)


def draw_slow_powerup(x, y):
    """Draw slow-motion powerup - clock symbol"""
    # Circle
    oled.rect(x - 2, y - 2, 5, 5, 1)
    # Clock hands
    oled.pixel(x, y, 1)
    oled.pixel(x, y - 1, 1)
    oled.pixel(x + 1, y, 1)


def draw_lives():
    """Draw lives counter"""
    for i in range(lives):
        x = 2 + (i * 6)
        y = 1
        oled.pixel(x, y, 1)
        oled.pixel(x + 2, y, 1)
        oled.pixel(x, y + 1, 1)
        oled.pixel(x + 1, y + 1, 1)
        oled.pixel(x + 2, y + 1, 1)
        oled.pixel(x + 1, y + 2, 1)


def draw_boss_health():
    """Draw boss health bar with phase indicator"""
    if boss_active:
        # Health bar background
        oled.rect(90, 1, 35, 4, 1)
        # Health fill
        health_width = int((boss_health / boss_max_health) * 33)
        if health_width > 0:
            oled.fill_rect(91, 2, health_width, 2, 1)
        
        # Phase indicator (small text)
        oled.text(str(boss_phase), 82, 0, 1)


def create_star():
    """Create asteroid"""
    y = random.randint(5, 28)
    return {'x': 127, 'y': y}


def create_heart():
    """Create health powerup"""
    y = random.randint(8, 26)
    return {'x': 127, 'y': y}


def create_slow_powerup():
    """Create slow-motion powerup"""
    y = random.randint(8, 26)
    return {'x': 127, 'y': y}


def create_boss_projectile():
    """Boss shoots at player"""
    global boss_y
    return {'x': 105, 'y': boss_y + 6}


def update_boss():
    """Update boss shooting - STATIONARY boss with varied projectile patterns!"""
    global boss_y, boss_direction, boss_shoot_timer, boss_projectiles, boss_phase
    
    # Determine current phase based on health
    old_phase = boss_phase
    if boss_health > 30:
        boss_phase = 1  # HARD
    elif boss_health > 15:
        boss_phase = 2  # VERY HARD
    else:
        boss_phase = 3  # IMPOSSIBLE
    
    # Boss stays centered vertically - NO MOVEMENT
    boss_y = 12
    
    # PHASE 1: HARD - Random height shots
    if boss_phase == 1:
        shoot_interval = 18
        if boss_shoot_timer == 0:
            # Shoot at random heights - harder to predict!
            random_y = random.randint(6, 26)
            boss_projectiles.append({'x': 105, 'y': random_y})
        
    # PHASE 2: VERY HARD - Multiple random shots
    elif boss_phase == 2:
        shoot_interval = 12
        if boss_shoot_timer == 0:
            # 2-3 shots at different random heights
            for i in range(random.randint(2, 3)):
                random_y = random.randint(6, 26)
                boss_projectiles.append({'x': 105, 'y': random_y})
        
    # PHASE 3: IMPOSSIBLE - SPRAY PATTERN!
    else:
        shoot_interval = 8
        if boss_shoot_timer == 0:
            # Random spray of 3-5 projectiles!
            num_shots = random.randint(3, 5)
            for i in range(num_shots):
                random_y = random.randint(6, 26)
                boss_projectiles.append({'x': 105, 'y': random_y})
    
    # Boss shoots projectiles
    boss_shoot_timer += 1
    if boss_shoot_timer > shoot_interval:
        boss_shoot_timer = 0
    
    return old_phase  # Return old phase for transition detection


def update_objects():
    """Update all game objects"""
    global stars, hearts, slow_powerups, boss_projectiles, score, game_over
    global lives, invincible_timer, slow_motion_timer, boss_active, boss_health, victory
    
    # Update timers
    if invincible_timer > 0:
        invincible_timer -= 1
    if slow_motion_timer > 0:
        slow_motion_timer -= 1
    
    # Speed multiplier for slow motion
    speed_mult = 0.4 if slow_motion_timer > 0 else 1.0
    current_speed = star_speed * speed_mult
    
    if boss_active:
        # BOSS BATTLE MODE
        old_phase = update_boss()
        
        # Move boss projectiles
        for proj in boss_projectiles:
            proj['x'] -= 4 * speed_mult
        
        # Remove off-screen projectiles
        boss_projectiles = [p for p in boss_projectiles if p['x'] > -5]
        
        # Check boss projectile collisions
        if invincible_timer == 0:
            for proj in boss_projectiles[:]:
                if (abs(proj['x'] - ship_x) < 5 and 
                    abs(proj['y'] - ship_y - 2) < 4):
                    lives -= 1
                    invincible_timer = INVINCIBLE_FRAMES
                    boss_projectiles.remove(proj)
                    
                    if lives <= 0:
                        game_over = True
                    break
        
        # Boss health decreases over time (faster for shorter, intense fight)
        boss_health -= 0.05  # Faster decrease = ~30-35 second fight
        
        if boss_health <= 0:
            victory = True
            boss_active = False
    
    else:
        # NORMAL MODE
        # Move stars
        for star in stars:
            star['x'] -= current_speed
        
        # Move hearts
        for heart in hearts:
            heart['x'] -= current_speed * 0.7
        
        # Move slow powerups
        for slow in slow_powerups:
            slow['x'] -= current_speed * 0.7
        
        # Remove off-screen objects
        stars = [s for s in stars if s['x'] > -5]
        hearts = [h for h in hearts if h['x'] > -5]
        slow_powerups = [s for s in slow_powerups if s['x'] > -5]
        
        # Spawn new objects
        if len(stars) < MAX_STARS and random.randint(0, 20) == 0:
            stars.append(create_star())
        
        if len(hearts) < 2 and random.randint(0, HEART_SPAWN_CHANCE) == 0:
            hearts.append(create_heart())
        
        if len(slow_powerups) < 1 and random.randint(0, SLOW_SPAWN_CHANCE) == 0:
            slow_powerups.append(create_slow_powerup())
        
        # Check star collisions
        if invincible_timer == 0:
            for star in stars[:]:
                if (abs(star['x'] - ship_x) < 5 and 
                    abs(star['y'] - ship_y - 2) < 4):
                    lives -= 1
                    invincible_timer = INVINCIBLE_FRAMES
                    stars.remove(star)
                    
                    if lives <= 0:
                        game_over = True
                    break
        
        # Check heart collection
        for heart in hearts[:]:
            if (abs(heart['x'] - ship_x) < 6 and 
                abs(heart['y'] - ship_y - 2) < 5):
                if lives < 5:
                    lives += 1
                hearts.remove(heart)
                score += 50
        
        # Check slow powerup collection
        for slow in slow_powerups[:]:
            if (abs(slow['x'] - ship_x) < 6 and 
                abs(slow['y'] - ship_y - 2) < 5):
                slow_motion_timer = SLOW_MOTION_DURATION
                slow_powerups.remove(slow)
                score += 100  # Bonus points
    
    # Increment score (HUGE bonus in slow motion!)
    if not game_over and not victory:
        if slow_motion_timer > 0:
            score += 5  # 5X POINTS in slow motion!
        else:
            score += 1


def check_buttons():
    """Check button inputs"""
    global ship_y
    
    if button_up.value() == 0:
        ship_y = max(5, ship_y - 3)
        time.sleep(0.03)
    
    if button_down.value() == 0:
        ship_y = min(27, ship_y + 3)
        time.sleep(0.03)


def draw_game():
    """Draw game screen"""
    oled.fill(0)
    
    if boss_active:
        # Boss battle UI
        draw_boss_health()
        draw_lives()  # SHOW LIVES during boss fight!
        draw_boss(boss_y)
        for proj in boss_projectiles:
            draw_boss_projectile(int(proj['x']), int(proj['y']))
    else:
        # Normal UI
        draw_lives()
        
        # Draw all objects
        for star in stars:
            draw_star(int(star['x']), int(star['y']))
        
        for heart in hearts:
            draw_heart(int(heart['x']), int(heart['y']))
        
        for slow in slow_powerups:
            draw_slow_powerup(int(slow['x']), int(slow['y']))
    
    # Always draw player ship
    draw_ship(ship_x, ship_y, invincible_timer > 0)
    
    # Show SLOW indicator in the MIDDLE (between hearts and score)
    if slow_motion_timer > 0 and not boss_active:
        oled.text('SLOW', 50, 0, 1)  # Centered position
    
    # Score
    if not boss_active:
        score_text = str(score // 10)
        oled.text(score_text, 128 - len(score_text) * 8, 0, 1)
    
    oled.show()


def draw_phase_transition(phase):
    """Show phase transition warning"""
    messages = {
        2: ['PHASE 2!', 'VERY HARD!'],
        3: ['FINAL PHASE!', 'GOOD LUCK!']
    }
    
    if phase in messages:
        for i in range(3):
            oled.fill(0)
            if i % 2 == 0:
                oled.text(messages[phase][0], 30, 8, 1)
                oled.text(messages[phase][1], 25, 18, 1)
            oled.show()
            time.sleep(0.25)
        time.sleep(0.3)


def draw_boss_intro():
    """Show boss introduction"""
    for i in range(3):
        oled.fill(0)
        if i % 2 == 0:
            oled.text('WARNING!', 30, 8, 1)
            oled.text('BOSS AHEAD!', 20, 18, 1)
        oled.show()
        time.sleep(0.3)
    time.sleep(0.5)


def draw_victory_screen():
    """Show victory animation"""
    # Sun/Moon reached!
    for frame in range(20):
        oled.fill(0)
        
        # Draw expanding sun
        size = min(frame, 10)
        cx, cy = 64, 16
        
        # Sun circle
        for angle in range(0, 360, 30):
            rad = 3.14159 * angle / 180
            x = int(cx + size * 0.7 * (1 if angle % 2 == 0 else 0.5) * (1 if frame % 2 == 0 else 0.8))
            y = int(cy + size * 0.7 * (1 if angle % 2 == 0 else 0.5) * (1 if frame % 2 == 0 else 0.8))
        
        # Draw simple sun
        oled.fill_rect(cx - size // 2, cy - size // 2, size, size, 1)
        
        if frame > 10:
            oled.text('VICTORY!', 35, 2, 1)
            oled.text('YOU WIN!', 35, 24, 1)
        
        oled.show()
        time.sleep(0.1)
    
    time.sleep(2)
    
    # Show final score
    oled.fill(0)
    oled.text('YOU ESCAPED!', 20, 4, 1)
    oled.text('Score: ' + str(score // 10), 30, 14, 1)
    oled.text('Press retry', 25, 24, 1)
    oled.show()


def draw_game_over():
    """Display game over screen"""
    oled.fill(0)
    oled.text('GAME OVER!', 20, 6, 1)
    oled.text('Score: ' + str(score // 10), 25, 16, 1)
    oled.text('Press retry', 25, 24, 1)
    oled.show()


def reset_game():
    """Reset to initial state"""
    global ship_y, stars, hearts, slow_powerups, boss_projectiles
    global score, game_over, victory, star_speed, lives, invincible_timer
    global slow_motion_timer, boss_active, boss_health, boss_y, boss_direction, boss_phase, boss_last_phase
    
    ship_y = 12
    stars = []
    hearts = []
    slow_powerups = []
    boss_projectiles = []
    score = 0
    game_over = False
    victory = False
    star_speed = 3
    lives = 3
    invincible_timer = 0
    slow_motion_timer = 0
    boss_active = False
    boss_health = 45
    boss_phase = 1
    boss_last_phase = 1
    boss_y = 12
    boss_direction = 1


def show_start_screen():
    """Show start screen"""
    oled.fill(0)
    oled.text('SPACE DODGE', 20, 2, 1)
    oled.text('EPIC v3.0', 30, 11, 1)
    
    # Draw hearts
    for i in range(3):
        draw_heart(35 + i * 10, 20)
    
    oled.text('Press Start!', 20, 27, 1)
    oled.show()
    
    while button_up.value() == 1 and button_down.value() == 1:
        time.sleep(0.1)
    
    time.sleep(0.3)


def main():
    """Main game loop"""
    global star_speed, boss_active, boss_health, boss_y, boss_phase, boss_last_phase
    
    show_start_screen()
    boss_intro_shown = False  # Track if we've shown boss intro this game
    
    while True:
        if victory:
            # VICTORY STATE
            draw_victory_screen()
            time.sleep(2)
            
            while button_up.value() == 1 and button_down.value() == 1:
                time.sleep(0.1)
            
            reset_game()
            boss_intro_shown = False  # Reset for next game
            time.sleep(0.3)
        
        elif not game_over:
            # PLAYING STATE
            check_buttons()
            update_objects()
            
            # Check for phase transitions during boss fight
            if boss_active and boss_phase != boss_last_phase:
                if boss_phase in [2, 3]:
                    draw_phase_transition(boss_phase)
                boss_last_phase = boss_phase
            
            draw_game()
            
            # Trigger boss battle (only show intro once per game!)
            if score >= BOSS_TRIGGER_SCORE and not boss_active and not boss_intro_shown:
                boss_active = True
                boss_health = 45
                boss_phase = 1
                boss_last_phase = 1
                boss_y = 12
                stars = []  # Clear screen for boss
                draw_boss_intro()
                boss_intro_shown = True  # Don't show again
            
            # Increase difficulty gradually
            if not boss_active and score % 400 == 0 and score > 0:
                star_speed = min(6, star_speed + 0.3)
            
            time.sleep(0.025)
        
        else:
            # GAME OVER STATE
            draw_game_over()
            time.sleep(2)
            
            while button_up.value() == 1 and button_down.value() == 1:
                time.sleep(0.1)
            
            reset_game()
            boss_intro_shown = False  # Reset for next game
            time.sleep(0.3)


try:
    main()
except Exception as e:
    import sys
    print("Crash:", e)
