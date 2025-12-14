from dataclasses import dataclass
from pathlib import Path
from typing import Optional

@dataclass(frozen=True)
class CertificatePaths:
    live_dir: Path
    fullchain: Path
    privkey: Path
    cert: Path
    chain: Path

@dataclass(frozen=True)
class ObtainResult:
    domain: str
    paths: CertificatePaths
    stdout: str
    stderr: str
    renewed: Optional[bool] = None  # certbot output parsing later if you want
