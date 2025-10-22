import pygame


class PlayerController:
    def __init__(self, sounds):
        self.sounds = sounds

    def handle_event(self, event, player, game_won):
        """Обработка дискретных событий (нажатия клавиш)"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_w and player.alive and not game_won:
                player.jump()
                self.sounds['jump'].play()

        if event.type == pygame.KEYUP:
            if event.key in [pygame.K_a, pygame.K_d]:
                player.stop_x()

    def update(self, player):
        """Обработка непрерывного ввода (зажатые клавиши)"""
        keys = pygame.key.get_pressed()
        if keys[pygame.K_a]:
            player.move("left")
        elif keys[pygame.K_d]:
            player.move("right")
        else:
            player.stop_x()