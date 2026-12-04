# main.py
# Launcher & Hub principal de CYBERDECK para MediaHub
import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import pygame
from core.theme import (
    COLOR_BG, COLOR_PANEL, COLOR_BORDER,
    COLOR_CYAN, COLOR_GREEN, COLOR_MAGENTA, COLOR_YELLOW,
    COLOR_TEXT, COLOR_TEXT_MUTED, COLOR_TEXT_DARK, COLOR_ACCENT,
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS
)
from core.sound import SoundEngine
from core.updater import check_for_update_async, download_and_install_update, get_current_version
from minigames.circuit import CircuitGame
from minigames.breach import BreachGame
from minigames.signal import SignalGame

class CyberDeckLauncher:
    def __init__(self):
        pygame.init()
        pygame.font.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("CyberDeck - MediaHub Cyber Suite")
        self.clock = pygame.time.Clock()
        self.sounds = SoundEngine.get_instance()

        # Fuentes
        self.font_brand = pygame.font.SysFont("Segoe UI, Arial, sans-serif", 34, bold=True)
        self.font_title = pygame.font.SysFont("Segoe UI, Arial, sans-serif", 22, bold=True)
        self.font_mid = pygame.font.SysFont("Segoe UI, Arial, sans-serif", 16, bold=True)
        self.font_body = pygame.font.SysFont("Segoe UI, Arial, sans-serif", 13)
        self.font_mono = pygame.font.SysFont("Consolas, Courier New, monospace", 13)

        self.current_screen = "MENU" # "MENU", "GAME_CIRCUIT", "GAME_BREACH", "GAME_SIGNAL"
        self.active_game = None

        # Definición de módulos de minijuegos con descripciones concisas
        self.modules = [
            {
                "id": "CIRCUIT",
                "tag": "MODULO // 01",
                "title": "CYBER CIRCUIT",
                "desc": "Bypass físico de energía rotando nodos y enrutando líneas de datos al servidor.",
                "color": COLOR_CYAN,
                "diff": "DIFICULTAD: BAJA",
            },
            {
                "id": "BREACH",
                "tag": "MODULO // 02",
                "title": "BREACH PROTOCOL",
                "desc": "Infiltración en memoria RAM seleccionando secuencias hexadecimales (Fila <-> Columna).",
                "color": COLOR_YELLOW,
                "diff": "DIFICULTAD: MEDIA",
            },
            {
                "id": "SIGNAL",
                "tag": "MODULO // 03",
                "title": "SIGNAL SYNCHRONIZER",
                "desc": "Calibración de osciloscopio analógico (Amplitud, Freq y Fase) para interceptar señales.",
                "color": COLOR_MAGENTA,
                "diff": "DIFICULTAD: ALTA",
            }
        ]
        self.selected_module = 0
        self.app_version = get_current_version()
        self.update_info = None
        self.update_downloading = False
        self.update_progress = 0
        self.update_error = ""
        self.update_btn_rect = pygame.Rect(685, 52, 210, 44)
        self._should_exit_for_update = False
        check_for_update_async(self._on_update_found)

    def _on_update_found(self, info):
        self.update_info = info

    def _trigger_update(self):
        if not self.update_info or self.update_downloading:
            return
        self.update_downloading = True
        self.update_progress = 0
        self.update_error = ""
        download_and_install_update(
            self.update_info,
            on_progress=lambda pct: setattr(self, "update_progress", pct),
            on_error=self._on_update_error,
            on_ready_to_exit=lambda: setattr(self, "_should_exit_for_update", True),
        )

    def _on_update_error(self, msg):
        self.update_downloading = False
        self.update_error = msg

    def start_game(self, game_id):
        if game_id == "CIRCUIT":
            self.active_game = CircuitGame(self.sounds)
            self.current_screen = "GAME_CIRCUIT"
            self.sounds.play('power')
        elif game_id == "BREACH":
            self.active_game = BreachGame(self.sounds)
            self.current_screen = "GAME_BREACH"
            self.sounds.play('power')
        elif game_id == "SIGNAL":
            self.active_game = SignalGame(self.sounds)
            self.current_screen = "GAME_SIGNAL"
            self.sounds.play('power')

    def handle_menu_click(self, pos):
        mx, my = pos
        if self.update_info and self.update_btn_rect.collidepoint(mx, my):
            self.sounds.play('click')
            self._trigger_update()
            return
        start_y = 150
        for idx, mod in enumerate(self.modules):
            card_rect = pygame.Rect(40, start_y + idx * 145, 880, 125)
            if card_rect.collidepoint(mx, my):
                self.selected_module = idx
                self.sounds.play('click')
                self.start_game(mod["id"])
                return

    def run(self):
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0

            # Procesamiento de eventos
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_m:
                        self.sounds.toggle_mute()
                    elif event.key == pygame.K_ESCAPE:
                        if self.current_screen != "MENU":
                            self.current_screen = "MENU"
                            self.active_game = None
                            self.sounds.play('click')
                        else:
                            running = False
                    elif event.key == pygame.K_r and self.active_game:
                        self.active_game.init_level()
                    elif event.key == pygame.K_u and self.current_screen == "MENU" and self.update_info:
                        self._trigger_update()

                if self.current_screen == "MENU":
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        self.handle_menu_click(event.pos)
                else:
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        if self.active_game:
                            self.active_game.handle_click(event.pos)

            if self._should_exit_for_update:
                running = False
                continue

            # Lógica de actualización
            if self.current_screen != "MENU" and self.active_game:
                self.active_game.update(dt)

            # Renderizado
            self.screen.fill(COLOR_BG)

            if self.current_screen == "MENU":
                self.draw_menu()
            else:
                if self.active_game:
                    self.active_game.draw(self.screen)

            pygame.display.flip()

        pygame.quit()
        sys.exit()

    def draw_menu(self):
        # Header principal estilo Deck
        header_rect = pygame.Rect(40, 30, 880, 100)
        pygame.draw.rect(self.screen, COLOR_PANEL, header_rect, border_radius=12)
        pygame.draw.rect(self.screen, COLOR_BORDER, header_rect, width=1, border_radius=12)

        # Indicador de estado y sonido
        sound_status = "MUTED" if self.sounds.muted else "ACTIVO"
        sound_color = COLOR_MAGENTA if self.sounds.muted else COLOR_GREEN
        tag_status = self.font_mono.render(f"AUDIO: {sound_status} [Tecla M]  |  v{self.app_version}  |  ONLINE", True, sound_color)
        self.screen.blit(tag_status, (65, 48))

        brand = self.font_brand.render("CYBERDECK", True, COLOR_CYAN)
        sub_brand = self.font_body.render("SUITE DE HACKEO Y PUZZLES // MEDIAHUB", True, COLOR_TEXT_MUTED)
        self.screen.blit(brand, (65, 70))
        self.screen.blit(sub_brand, (270, 82))

        # Botón de actualización standalone en el header si hay un nuevo release
        mx, my = pygame.mouse.get_pos()
        if self.update_info:
            is_upd_hover = self.update_btn_rect.collidepoint(mx, my)
            upd_bg = COLOR_CYAN if (is_upd_hover and not self.update_downloading) else (22, 46, 62)
            upd_txt = COLOR_BG if (is_upd_hover and not self.update_downloading) else COLOR_CYAN
            pygame.draw.rect(self.screen, upd_bg, self.update_btn_rect, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_CYAN, self.update_btn_rect, width=2, border_radius=8)
            if self.update_downloading:
                lbl_text = f"ACTUALIZANDO {self.update_progress}%"
            elif self.update_error:
                lbl_text = "REINTENTAR UPDATE [U]"
            else:
                lbl_text = f"ACTUALIZAR v{self.update_info['version']} [U]"
            upd_lbl = self.font_mono.render(lbl_text, True, upd_txt)
            self.screen.blit(upd_lbl, upd_lbl.get_rect(center=self.update_btn_rect.center))

        # Tarjetas de selección de módulo
        start_y = 150
        for idx, mod in enumerate(self.modules):
            card_rect = pygame.Rect(40, start_y + idx * 145, 880, 125)
            is_hover = card_rect.collidepoint(mx, my)
            bg_col = (26, 33, 44) if is_hover else COLOR_PANEL
            border_col = mod["color"] if is_hover else COLOR_BORDER

            pygame.draw.rect(self.screen, bg_col, card_rect, border_radius=10)
            pygame.draw.rect(self.screen, border_col, card_rect, width=2 if is_hover else 1, border_radius=10)

            # Etiqueta y Título
            tag = self.font_mono.render(mod["tag"], True, mod["color"])
            title = self.font_title.render(mod["title"], True, COLOR_TEXT)
            desc = self.font_body.render(mod["desc"], True, COLOR_TEXT_MUTED)
            diff = self.font_mono.render(mod["diff"], True, COLOR_ACCENT)

            # Margen izquierdo ordenado y holgado
            self.screen.blit(tag, (65, start_y + idx * 145 + 18))
            self.screen.blit(title, (65, start_y + idx * 145 + 38))
            self.screen.blit(desc, (65, start_y + idx * 145 + 68))
            self.screen.blit(diff, (65, start_y + idx * 145 + 93))

            # Botón de acción lateral (con suficiente separación del texto)
            btn_rect = pygame.Rect(720, start_y + idx * 145 + 40, 175, 45)
            btn_bg = mod["color"] if is_hover else (30, 40, 52)
            btn_txt_col = COLOR_BG if is_hover else COLOR_TEXT
            pygame.draw.rect(self.screen, btn_bg, btn_rect, border_radius=6)
            pygame.draw.rect(self.screen, mod["color"], btn_rect, width=1, border_radius=6)
            btn_lbl = self.font_mid.render("EJECUTAR >", True, btn_txt_col)
            self.screen.blit(btn_lbl, btn_lbl.get_rect(center=btn_rect.center))

        # Footer informativo
        footer = self.font_body.render("MediaHub Ecosistema  •  Usa [ESC] para salir o volver al menú  •  [M] para alternar audio", True, COLOR_TEXT_DARK)
        self.screen.blit(footer, footer.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 25)))

if __name__ == "__main__":
    app = CyberDeckLauncher()
    app.run()
