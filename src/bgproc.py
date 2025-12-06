import subprocess
from pathlib import Path
from typing import List, Optional


class BgProcess:
    def __init__(self, cmd: List[str], log_file: str, err_file: str):
        self.cmd = cmd
        self.log_path = Path(log_file)
        self.err_path = Path(err_file)
        self.proc: Optional[subprocess.Popen] = None
        self._log_fh = None
        self._err_fh = None
        
    def start(self) -> None:
        if self.proc is not None and self.proc.poll() is None:
            return  # already running

        self._log_fh = self.log_path.open("w", buffering=1)  # line-buffered
        self._err_fh = self.err_path.open("w", buffering=1)  # line-buffered
        self.proc = subprocess.Popen(
            self.cmd,
            stdout=self._log_fh,
            stderr=self._err_fh,
            start_new_session=True,  # detached from Python's process group
        )

    def is_running(self) -> bool:
        # Check if child process has terminated. Set and return returncode attribute. Otherwise, returns None.
        return self.proc is not None and self.proc.poll() is None

    def stop(self, timeout: float = 5.0) -> None:
        if not self.is_running():
            return

        self.proc.terminate()
        try:
            self.proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()

        if self._log_fh is not None:
            self._log_fh.close()
            self._log_fh = None

        if self._err_fh is not None:
            self._err_fh.close()
            self._err_fh = None
