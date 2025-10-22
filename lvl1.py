import pygame


class Camera:
    def __init__(self, level_width, screen_width):
        self.x = 0
        self.level_width = level_width
        self.screen_width = screen_width

    def update(self, player_x, player_width):
        target_x = player_x - self.screen_width // 2 + player_width // 2
        self.x = max(0, min(target_x, self.level_width - self.screen_width))

    def apply(self, entity):
        return entity.x - self.x, entity.y


class Player:
    def __init__(self, x, y, image):
        self.width = 40
        self.height = 40
        self.x = x
        self.y = y
        self.vel_y = 0
        self.vel_x = 0
        self.jump_power = -15
        self.gravity = 0.8
        self.is_jumping = False
        self.speed = 5
        self.color = (255, 0, 0)
        self.alive = True
        self.image = image

    def draw(self, surface, camera):
        if self.alive:
            x, y = camera.apply(self)
            surface.blit(self.image, (x, y))

    def jump(self):
        if not self.is_jumping and self.alive:
            self.vel_y = self.jump_power
            self.is_jumping = True

    def move(self, direction):
        if not self.alive:
            return

        if direction == "left":
            self.vel_x = -self.speed
        elif direction == "right":
            self.vel_x = self.speed

    def stop_x(self):
        self.vel_x = 0

    def update(self, platforms, pipes, enemies):
        if not self.alive:
            return False

        old_x, old_y = self.x, self.y

        # Гравитация
        self.vel_y += self.gravity
        self.y += self.vel_y

        # Движение по X
        self.x += self.vel_x

        # Ограничение по левому краю
        if self.x < 0:
            self.x = 0

        on_ground = False

        # Проверка столкновений с платформами и трубами
        for obj in platforms + pipes:
            # Столкновение сверху
            if (self.y + self.height >= obj.y and
                    self.y + self.height <= obj.y + obj.height and
                    self.x + self.width > obj.x and
                    self.x < obj.x + obj.width and
                    self.vel_y > 0):

                self.y = obj.y - self.height
                self.vel_y = 0
                self.is_jumping = False
                on_ground = True

            # Столкновение снизу
            elif (self.y <= obj.y + obj.height and
                  self.y >= obj.y and
                  self.x + self.width > obj.x and
                  self.x < obj.x + obj.width and
                  self.vel_y < 0):

                self.y = obj.y + obj.height
                self.vel_y = 0

        # Проверка столкновений по X
        for obj in platforms + pipes:
            if (self.x + self.width > obj.x and
                    self.x < obj.x + obj.width and
                    self.y + self.height > obj.y and
                    self.y < obj.y + obj.height):

                if old_x + self.width <= obj.x:
                    self.x = obj.x - self.width
                elif old_x >= obj.x + obj.width:
                    self.x = obj.x + obj.width

        # Проверка столкновений с врагами
        for enemy in enemies:
            if (self.x + self.width > enemy.x and
                    self.x < enemy.x + enemy.width and
                    self.y + self.height > enemy.y and
                    self.y < enemy.y + enemy.height):
                self.die()
                return on_ground

        # Проверка падения
        if self.y > 600:  # SCREEN_HEIGHT
            self.die()

        return on_ground

    def die(self):
        self.alive = False

    def respawn(self):
        self.x = 100
        self.y = 450  # SCREEN_HEIGHT - 150
        self.vel_y = 0
        self.vel_x = 0
        self.is_jumping = False
        self.alive = True


class Enemy:
    def __init__(self, x, y, image, move_range=100, speed=2):
        self.width = 40
        self.height = 40
        self.x = x
        self.y = y
        self.start_x = x
        self.move_range = move_range
        self.speed = speed
        self.direction = 1
        self.color = (255, 0, 255)
        self.image = image
        self.flipped_image = pygame.transform.flip(self.image, True, False)

    def update(self):
        self.x += self.speed * self.direction
        if self.x > self.start_x + self.move_range:
            self.direction = -1
        elif self.x < self.start_x:
            self.direction = 1

    def draw(self, surface, camera):
        x, y = camera.apply(self)
        if self.direction > 0:
            surface.blit(self.image, (x, y))
        else:
            surface.blit(self.flipped_image, (x, y))


class Platform:
    def __init__(self, x, y, width, height, color=(139, 69, 19)):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = color

    def draw(self, surface, camera):
        x, y = camera.apply(self)
        pygame.draw.rect(surface, self.color, (x, y, self.width, self.height))


class Pipe:
    def __init__(self, x, height):
        self.x = x
        self.y = 550 - height  # SCREEN_HEIGHT - 50 - height
        self.width = 60
        self.height = height
        self.color = (0, 255, 0)

    def draw(self, surface, camera):
        x, y = camera.apply(self)
        pygame.draw.rect(surface, self.color, (x, y, self.width, self.height))
        pygame.draw.rect(surface, (0, 100, 0), (x, y, self.width, 20))


class Finish:
    def __init__(self, x):
        self.x = x
        self.y = 400  # SCREEN_HEIGHT - 200
        self.width = 30
        self.height = 150
        self.flag_y = self.y + 10

    def draw(self, surface, camera):
        x, y = camera.apply(self)
        pygame.draw.rect(surface, (128, 128, 128), (x, y, 5, self.height))
        pygame.draw.polygon(surface, (255, 0, 0), [
            (x + 5, self.flag_y),
            (x + 30, self.flag_y + 15),
            (x + 5, self.flag_y + 30)
        ])


class Level1:
    def __init__(self, screen_width, screen_height, player_image, enemy_image, player_controller):
        self.SCREEN_WIDTH = screen_width
        self.SCREEN_HEIGHT = screen_height
        self.LEVEL_WIDTH = 3500

        self.player_controller = player_controller
        self.player = Player(100, screen_height - 150, player_image)
        self.camera = Camera(self.LEVEL_WIDTH, screen_width)
        self.game_won = False

        self.platforms = []
        self.pipes = []
        self.enemies = []

        self.create_level(enemy_image)

        self.finish = Finish(self.LEVEL_WIDTH - 100)
        self.platforms.append(Platform(self.finish.x, self.finish.y, self.finish.width, self.finish.height))

    def create_level(self, enemy_image):
        # Основная земля
        self.platforms.append(Platform(0, self.SCREEN_HEIGHT - 50, self.LEVEL_WIDTH, 50, (0, 255, 0)))

        # Платформы
        self.platforms.append(Platform(200, self.SCREEN_HEIGHT - 150, 100, 20))
        self.platforms.append(Platform(400, self.SCREEN_HEIGHT - 200, 100, 20))
        self.platforms.append(Platform(600, self.SCREEN_HEIGHT - 250, 100, 20))
        self.platforms.append(Platform(800, self.SCREEN_HEIGHT - 150, 80, 20))
        self.platforms.append(Platform(900, self.SCREEN_HEIGHT - 200, 80, 20))
        self.platforms.append(Platform(1000, self.SCREEN_HEIGHT - 250, 80, 20))
        self.platforms.append(Platform(1100, self.SCREEN_HEIGHT - 200, 80, 20))
        self.platforms.append(Platform(1200, self.SCREEN_HEIGHT - 150, 80, 20))
        self.platforms.append(Platform(1400, self.SCREEN_HEIGHT - 300, 200, 20))
        self.platforms.append(Platform(1700, self.SCREEN_HEIGHT - 350, 150, 20))
        self.platforms.append(Platform(1900, self.SCREEN_HEIGHT - 150, 100, 20))
        self.platforms.append(Platform(2050, self.SCREEN_HEIGHT - 150, 100, 20))
        self.platforms.append(Platform(2200, self.SCREEN_HEIGHT - 150, 100, 20))
        self.platforms.append(Platform(2400, self.SCREEN_HEIGHT - 200, 300, 20))
        self.platforms.append(Platform(2800, self.SCREEN_HEIGHT - 250, 200, 20))

        # Враги
        self.enemies.append(Enemy(620, self.SCREEN_HEIGHT - 290, enemy_image, move_range=60))
        self.enemies.append(Enemy(820, self.SCREEN_HEIGHT - 190, enemy_image, move_range=40))
        self.enemies.append(Enemy(1020, self.SCREEN_HEIGHT - 290, enemy_image, move_range=40))
        self.enemies.append(Enemy(1220, self.SCREEN_HEIGHT - 190, enemy_image, move_range=40))
        self.enemies.append(Enemy(1450, self.SCREEN_HEIGHT - 340, enemy_image, move_range=100))
        self.enemies.append(Enemy(1720, self.SCREEN_HEIGHT - 390, enemy_image, move_range=80))
        self.enemies.append(Enemy(1920, self.SCREEN_HEIGHT - 190, enemy_image, move_range=60))
        self.enemies.append(Enemy(2220, self.SCREEN_HEIGHT - 190, enemy_image, move_range=60))
        self.enemies.append(Enemy(2420, self.SCREEN_HEIGHT - 240, enemy_image, move_range=100))
        self.enemies.append(Enemy(2620, self.SCREEN_HEIGHT - 240, enemy_image, move_range=100))
        self.enemies.append(Enemy(2820, self.SCREEN_HEIGHT - 290, enemy_image, move_range=80))

        # Трубы
        self.pipes.append(Pipe(500, 100))
        self.pipes.append(Pipe(1300, 150))
        self.pipes.append(Pipe(2000, 120))
        self.pipes.append(Pipe(2600, 180))

    def update(self):
        self.player.update(self.platforms, self.pipes, self.enemies)
        self.camera.update(self.player.x, self.player.width)

        for enemy in self.enemies:
            enemy.update()

    def draw(self, surface, camera):
        for platform in self.platforms:
            platform.draw(surface, camera)

        for pipe in self.pipes:
            pipe.draw(surface, camera)

        for enemy in self.enemies:
            enemy.draw(surface, camera)

        self.finish.draw(surface, camera)
        self.player.draw(surface, camera)

    def check_win_condition(self):
        return (self.player.x + self.player.width > self.finish.x and
                self.player.x < self.finish.x + self.finish.width and
                self.player.y + self.player.height > self.finish.y and
                self.player.y < self.finish.y + self.finish.height)

    def reset_level(self):
        self.player.respawn()
        self.camera = Camera(self.LEVEL_WIDTH, self.SCREEN_WIDTH)
        self.game_won = False