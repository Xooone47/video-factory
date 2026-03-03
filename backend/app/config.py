from dataclasses import dataclass


@dataclass
class Settings:
    app_name: str = "Video Factory"
    whisper_model: str = "small"
    whisper_device: str = "auto"
    upload_dir: str = "uploads"
    output_dir: str = "outputs"


settings = Settings()
