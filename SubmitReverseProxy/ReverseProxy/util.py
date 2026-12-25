import tarfile
import shutil
import os
import logging
from typing import Dict, List, Optional, Tuple

from .config import SITES_DIR, TARS_DIR

def _extract(tar: tarfile.TarFile, folder: str) -> None:
    unpacked: Dict[str, str] = {}
    identical: List[Tuple[str, str]] = []

    def files_and_folders(member: tarfile.TarInfo, path: str) -> Optional[tarfile.TarInfo]:
        if member.isfile() or member.isdir():
            filtered = tarfile.data_filter(member, path)
            if member.isfile():
                unpacked[member.name] = filtered.name
            return filtered
        # Identical figures are archived as hard links to the first. Copy that one once it is
        # unpacked, since reading it from a compressed archive again is slow.
        if member.islnk() and member.linkname in unpacked:
            identical.append((unpacked[member.linkname], tarfile.data_filter(member, path).name))
        return None

    tar.extractall(folder, filter=files_and_folders)
    for source, copy in identical:
        if source != copy:
            shutil.copyfile(os.path.join(folder, source), os.path.join(folder, copy))

def untar(id, conference_proceeding: bool = False) -> str:
    with tarfile.open(f'{TARS_DIR}{id}') as tar:
        if conference_proceeding:
            _extract(tar, f'{SITES_DIR}{id}') # These aren't in a folder
        else:
            _extract(tar, SITES_DIR)
        tar.close()
    logging.info(os.listdir(SITES_DIR))
    logging.info(os.listdir(f'{SITES_DIR}{id}'))
    return f'{SITES_DIR}{id}'

def clean_up (id: int) -> bool:
    try:
        shutil.rmtree(f'{SITES_DIR}{id}')
        os.remove(f'{TARS_DIR}{id}')
        return True
    except Exception:
        return False
