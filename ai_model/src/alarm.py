"""
alarm.py
────────
Uxlab qolish aniqlanganda alarm tovush chiqaradi.

Pygame ishlatamiz, chunki:
- Cross-platform (Linux, Windows, Mac)
- Sodda API
- Loop qilish oson
"""

import pygame
import os
from typing import Optional


class AlarmService:
    """Alarm tovushini boshqaradi."""

    def __init__(self, sound_path: str, volume: float = 1.0):
        """
        Args:
            sound_path: MP3 yoki WAV fayl yo'li
            volume: Tovush balandligi (0.0 - 1.0)
        """
        self.sound_path = sound_path
        self.volume = volume
        self.is_playing = False
        self._sound: Optional[pygame.mixer.Sound] = None

        # Pygame mixer'ni ishga tushirish
        try:
            pygame.mixer.init()
            self._load_sound()
        except pygame.error as e:
            print(f"⚠️  Pygame mixer ishga tushmadi: {e}")

    def _load_sound(self):
        """Tovush faylini yuklash."""
        if not os.path.exists(self.sound_path):
            print(f"⚠️  Tovush fayli topilmadi: {self.sound_path}")
            return

        try:
            self._sound = pygame.mixer.Sound(self.sound_path)
            self._sound.set_volume(self.volume)
        except pygame.error as e:
            print(f"⚠️  Tovushni yuklab bo'lmadi: {e}")

    def play(self):
        """Alarm tovushini chalish (cheksiz loop)."""
        if self._sound is None:
            print("🔔 ALARM! (tovush yo'q)")
            return

        if not self.is_playing:
            self._sound.play(loops=-1)  # -1 = cheksiz loop
            self.is_playing = True
            print("🔔 ALARM CHALINMOQDA!")

    def stop(self):
        """Alarm tovushini to'xtatish."""
        if self._sound is None:
            return

        if self.is_playing:
            self._sound.stop()
            self.is_playing = False
            print("✅ Alarm to'xtatildi")

    def cleanup(self):
        """Resurslarni tozalash."""
        self.stop()
        pygame.mixer.quit()