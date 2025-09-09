import pygame
import math
import random

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 200, 0)
LIGHT_GREEN = (100, 255, 100)
BRIGHT_GREEN = (50, 255, 100)
VIBRANT_GREEN = (0, 255, 150)
CYAN = (0, 255, 255)
BRIGHT_CYAN = (100, 255, 255)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
TEAL = (0, 200, 200)
NEON_GREEN = (57, 255, 20)

class DragonSegment:
    def __init__(self, x, y, size):
        self.x = x
        self.y = y
        self.size = size
        self.target_x = x
        self.target_y = y
        self.angle = 0
        self.glow_intensity = 1.0
        
class CursorDragon:
    def __init__(self):
        self.segments = []
        self.num_segments = 20
        self.segment_distance = 22
        
        # Initialize dragon segments
        for i in range(self.num_segments):
            size = max(4, 28 - i * 1.1)  # Head is largest, tail gets smaller
            segment = DragonSegment(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, size)
            self.segments.append(segment)
            
        self.trail_particles = []
        self.glow_particles = []
        self.spiral_offset = 0
        
    def update(self, mouse_pos):
        # Update head to follow mouse with smooth acceleration
        head = self.segments[0]
        target_x, target_y = mouse_pos
        
        # Smooth movement for head
        dx = target_x - head.x
        dy = target_y - head.y
        distance = math.sqrt(dx * dx + dy * dy)
        
        if distance > 0:
            speed = min(distance * 0.15, 12)  # More responsive movement
            head.x += (dx / distance) * speed
            head.y += (dy / distance) * speed
            # Update head angle for direction
            head.angle = math.atan2(dy, dx)
        
        # Update body segments to follow with improved physics
        for i in range(1, self.num_segments):
            current = self.segments[i]
            target = self.segments[i - 1]
            
            dx = target.x - current.x
            dy = target.y - current.y
            distance = math.sqrt(dx * dx + dy * dy)
            
            if distance > self.segment_distance:
                # Move towards the target segment
                move_x = (dx / distance) * (distance - self.segment_distance)
                move_y = (dy / distance) * (distance - self.segment_distance)
                current.x += move_x * 0.9  # Smoother following
                current.y += move_y * 0.9
                
            # Update segment angle
            if distance > 0:
                current.angle = math.atan2(dy, dx)
            
            # Animate glow intensity
            current.glow_intensity = 0.7 + 0.3 * math.sin(pygame.time.get_ticks() * 0.005 + i * 0.5)
        
        # Enhanced trail particles with spiral effect
        self.spiral_offset += 0.1
        for i in range(len(self.segments) - 8, len(self.segments)):
            if i >= 0 and random.random() < 0.4:
                segment = self.segments[i]
                spiral_angle = self.spiral_offset + i * 0.3
                spiral_radius = 8 + i * 0.5
                
                particle_x = segment.x + math.cos(spiral_angle) * spiral_radius
                particle_y = segment.y + math.sin(spiral_angle) * spiral_radius
                
                particle = {
                    'x': particle_x,
                    'y': particle_y,
                    'vx': random.uniform(-1, 1),
                    'vy': random.uniform(-1, 1),
                    'life': 35,
                    'max_life': 35,
                    'size': random.uniform(2, 8),
                    'color_type': random.choice(['green', 'cyan'])
                }
                self.trail_particles.append(particle)
        
        # Update trail particles with better physics
        for particle in self.trail_particles[:]:
            particle['life'] -= 1
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['vx'] *= 0.98  # Slight drag
            particle['vy'] *= 0.98
            particle['size'] *= 0.99  # Shrink over time
            
            if particle['life'] <= 0 or particle['size'] < 0.5:
                self.trail_particles.remove(particle)
        
        # Add glow particles around head
        if random.random() < 0.6:
            angle = random.uniform(0, 2 * math.pi)
            radius = random.uniform(head.size + 5, head.size + 20)
            glow_particle = {
                'x': head.x + math.cos(angle) * radius,
                'y': head.y + math.sin(angle) * radius,
                'life': 20,
                'size': random.uniform(3, 8),
                'angle': angle,
                'radius': radius
            }
            self.glow_particles.append(glow_particle)
        
        # Update glow particles
        for particle in self.glow_particles[:]:
            particle['life'] -= 1
            particle['radius'] += 0.5  # Expand outward
            particle['size'] *= 0.95
            
            if particle['life'] <= 0:
                self.glow_particles.remove(particle)
    
    def draw(self, screen):
        # Draw glow particles around head first
        head = self.segments[0]
        for particle in self.glow_particles:
            alpha = int(255 * (particle['life'] / 20.0))
            if alpha > 0:
                glow_surface = pygame.Surface((int(particle['size'] * 2), int(particle['size'] * 2)), pygame.SRCALPHA)
                pygame.draw.circle(glow_surface, (100, 255, 255, alpha // 2), 
                                 (int(particle['size']), int(particle['size'])), int(particle['size']))
                screen.blit(glow_surface, (particle['x'] - particle['size'], particle['y'] - particle['size']))
        
        # Draw enhanced trail particles with different colors
        for particle in self.trail_particles:
            alpha = particle['life'] / particle['max_life']
            
            if particle['color_type'] == 'green':
                base_color = NEON_GREEN
            else:
                base_color = BRIGHT_CYAN
                
            color_intensity = int(255 * alpha)
            particle_color = (min(255, int(base_color[0] * alpha)), 
                            min(255, int(base_color[1] * alpha)), 
                            min(255, int(base_color[2] * alpha)))
            
            if particle['size'] > 0.5:
                # Draw particle with glow
                size = int(particle['size'])
                if size > 0:
                    # Inner bright core
                    pygame.draw.circle(screen, particle_color, 
                                     (int(particle['x']), int(particle['y'])), size)
                    # Outer glow effect
                    if size > 1:
                        outer_color = (particle_color[0] // 3, particle_color[1] // 3, particle_color[2] // 3)
                        pygame.draw.circle(screen, outer_color, 
                                         (int(particle['x']), int(particle['y'])), size + 1, 1)
        
        # Draw dragon body with enhanced visuals (from tail to head)
        for i in range(len(self.segments) - 1, 0, -1):
            segment = self.segments[i]
            
            # Calculate body gradient and glow
            body_ratio = i / len(self.segments)
            glow_mult = segment.glow_intensity
            
            # Body color with gradient from tail to head
            if i >= len(self.segments) - 3:  # Tail segments
                base_color = TEAL
                glow_color = BRIGHT_CYAN
            else:
                green_intensity = int(180 + 75 * body_ratio)
                base_color = (0, min(255, green_intensity), int(50 + 100 * body_ratio))
                glow_color = VIBRANT_GREEN
            
            # Draw multiple layers for depth
            segment_size = int(segment.size)
            pos = (int(segment.x), int(segment.y))
            
            # Outer glow layer
            if segment_size > 2:
                outer_glow = (int(glow_color[0] * 0.3 * glow_mult), 
                            int(glow_color[1] * 0.3 * glow_mult), 
                            int(glow_color[2] * 0.3 * glow_mult))
                pygame.draw.circle(screen, outer_glow, pos, segment_size + 3)
            
            # Middle glow
            if segment_size > 1:
                mid_glow = (int(glow_color[0] * 0.6 * glow_mult), 
                          int(glow_color[1] * 0.6 * glow_mult), 
                          int(glow_color[2] * 0.6 * glow_mult))
                pygame.draw.circle(screen, mid_glow, pos, segment_size + 1)
            
            # Main body
            pygame.draw.circle(screen, base_color, pos, segment_size)
            
            # Inner highlight
            highlight_color = (min(255, base_color[0] + 50), 
                             min(255, base_color[1] + 50), 
                             min(255, base_color[2] + 50))
            if segment_size > 3:
                pygame.draw.circle(screen, highlight_color, pos, max(1, segment_size - 2))
        
        # Draw enhanced dragon head
        head = self.segments[0]
        head_pos = (int(head.x), int(head.y))
        head_size = int(head.size)
        
        # Head glow layers (multiple for intensity)
        for glow_layer in range(4):
            glow_radius = head_size + (4 - glow_layer) * 4
            alpha = 40 - glow_layer * 8
            glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(glow_surface, (0, 255, 200, alpha), 
                             (glow_radius, glow_radius), glow_radius)
            screen.blit(glow_surface, (head.x - glow_radius, head.y - glow_radius))
        
        # Main head body
        pygame.draw.circle(screen, NEON_GREEN, head_pos, head_size)
        
        # Head highlight
        highlight_offset = head_size // 3
        highlight_pos = (head_pos[0] - highlight_offset//2, head_pos[1] - highlight_offset//2)
        pygame.draw.circle(screen, BRIGHT_GREEN, highlight_pos, head_size // 2)
        
        # Enhanced eyes with direction
        eye_distance = head.size * 0.6
        eye_angle_offset = 0.8  # Slightly forward-facing
        
        # Calculate eye positions based on head direction
        if hasattr(head, 'angle'):
            left_eye_angle = head.angle + eye_angle_offset
            right_eye_angle = head.angle - eye_angle_offset
        else:
            left_eye_angle = eye_angle_offset
            right_eye_angle = -eye_angle_offset
            
        left_eye = (int(head.x + math.cos(left_eye_angle) * eye_distance * 0.7), 
                   int(head.y + math.sin(left_eye_angle) * eye_distance * 0.7))
        right_eye = (int(head.x + math.cos(right_eye_angle) * eye_distance * 0.7), 
                    int(head.y + math.sin(right_eye_angle) * eye_distance * 0.7))
        
        # Draw eyes with glow
        eye_size = max(3, head_size // 4)
        
        # Eye glow
        for eye_pos in [left_eye, right_eye]:
            pygame.draw.circle(screen, BRIGHT_CYAN, eye_pos, eye_size + 2)
            pygame.draw.circle(screen, WHITE, eye_pos, eye_size)
            pygame.draw.circle(screen, CYAN, eye_pos, max(1, eye_size - 1))
            # Pupil
            pygame.draw.circle(screen, BLACK, eye_pos, max(1, eye_size - 2))
        
        # Add small horns or spikes on head
        if head_size > 15:
            horn_length = head_size // 3
            horn_angle1 = (head.angle if hasattr(head, 'angle') else 0) + math.pi * 0.7
            horn_angle2 = (head.angle if hasattr(head, 'angle') else 0) - math.pi * 0.7
            
            horn1_end = (int(head.x + math.cos(horn_angle1) * horn_length),
                        int(head.y + math.sin(horn_angle1) * horn_length))
            horn2_end = (int(head.x + math.cos(horn_angle2) * horn_length),
                        int(head.y + math.sin(horn_angle2) * horn_length))
            
            pygame.draw.line(screen, BRIGHT_GREEN, head_pos, horn1_end, 3)
            pygame.draw.line(screen, BRIGHT_GREEN, head_pos, horn2_end, 3)
            pygame.draw.circle(screen, NEON_GREEN, horn1_end, 2)
            pygame.draw.circle(screen, NEON_GREEN, horn2_end, 2)

def main():
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Interactive Cursor Dragon")
    clock = pygame.time.Clock()
    
    dragon = CursorDragon()
    
    # Hide system cursor and use custom cursor
    pygame.mouse.set_visible(False)
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
        
        # Get mouse position
        mouse_pos = pygame.mouse.get_pos()
        
        # Update dragon
        dragon.update(mouse_pos)
        
        # Draw everything
        screen.fill(BLACK)
        dragon.draw(screen)
        
        # Draw cursor indicator
        pygame.draw.circle(screen, CYAN, mouse_pos, 3)
        pygame.draw.circle(screen, WHITE, mouse_pos, 3, 1)
        
        # Instructions
        font = pygame.font.Font(None, 36)
        text = font.render("Move your mouse to control the dragon!", True, WHITE)
        screen.blit(text, (10, 10))
        
        text2 = font.render("Press ESC to exit", True, WHITE)
        screen.blit(text2, (10, 50))
        
        pygame.display.flip()
        clock.tick(60)  # 60 FPS
    
    pygame.quit()

if __name__ == "__main__":
    main()