from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Optional, Sequence

from .errors import CertbotExecutionError, CertbotNotFoundError
from .models import CertificatePaths, ObtainResult


@dataclass
class CertbotClient:
    certbot_bin: str = "certbot"
    work_dir: Optional[Path] = None
    config_dir: Optional[Path] = None
    logs_dir: Optional[Path] = None

    def _base_args(self) -> list[str]:
        args: list[str] = [self.certbot_bin]
        if self.work_dir:
            args += ["--work-dir", str(self.work_dir)]
        if self.config_dir:
            args += ["--config-dir", str(self.config_dir)]
        if self.logs_dir:
            args += ["--logs-dir", str(self.logs_dir)]
        return args

    def _run(self, args: Sequence[str]) -> tuple[str, str]:
        if shutil.which(self.certbot_bin) is None:
            raise CertbotNotFoundError(
                f"'{self.certbot_bin}' not found in PATH. Install certbot or set certbot_bin."
            )

        p = subprocess.run(
            list(args),
            text=True,
            capture_output=True,
        )

        if p.returncode != 0:
            raise CertbotExecutionError(
                message="Certbot command failed",
                returncode=p.returncode,
                stdout=p.stdout,
                stderr=p.stderr,
            )
        return p.stdout, p.stderr

    def obtain_dns_manual(
        self,
        *,
        domain: str,
        email: str,
        auth_hook: Path,
        cleanup_hook: Path,
        cert_name: Optional[str] = None,
        agree_tos: bool = True,
        staging: bool = False,
        extra_args: Optional[Iterable[str]] = None,
    ) -> ObtainResult:
        """
        Obtain/renew a cert using DNS-01 manual hooks.

        This runs:
          certbot certonly --manual --preferred-challenges dns ...
        """
        args = self._base_args() + [
            "certonly",
            "--non-interactive",
            "--manual",
            "--preferred-challenges",
            "dns",
            "-d",
            domain,
            "--email",
            email,
            "--manual-auth-hook",
            str(auth_hook),
            "--manual-cleanup-hook",
            str(cleanup_hook),
        ]

        if agree_tos:
            args.append("--agree-tos")
        if staging:
            args.append("--staging")
        if cert_name:
            args += ["--cert-name", cert_name]

        if extra_args:
            args += list(extra_args)

        stdout, stderr = self._run(args)

        # Where certbot usually stores certs: config_dir/live/<cert_name or domain>/
        live_root = (self.config_dir or Path("/etc/letsencrypt")) / "live"
        live_dir = live_root / (cert_name or domain)

        paths = CertificatePaths(
            live_dir=live_dir,
            fullchain=live_dir / "fullchain.pem",
            privkey=live_dir / "privkey.pem",
            cert=live_dir / "cert.pem",
            chain=live_dir / "chain.pem",
        )

        return ObtainResult(domain=domain, paths=paths, stdout=stdout, stderr=stderr)
