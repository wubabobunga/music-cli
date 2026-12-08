__version__ = "1.0.0"
from .analyzers import Playlist
from .logger import setup_logging
from .pipeline import MusicPipeline
__all__ = ["Playlist", "MusicPipeline", "setup_logging", "__version__"]
