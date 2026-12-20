from abc import ABC, abstractmethod


class Speech(ABC):
    @abstractmethod
    def speak(self, text, settings, path):
        """Render one independent WAV segment."""
