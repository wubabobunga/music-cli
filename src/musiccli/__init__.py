"""musiccli — пакет для управления и фильтрации музыкальной библиотеки."""
__version__ = "1.0.0"
from .analyzers import Playlist
from .pipeline import MusicPipeline
__all__ = ["Playlist", "MusicPipeline", "__version__"]
