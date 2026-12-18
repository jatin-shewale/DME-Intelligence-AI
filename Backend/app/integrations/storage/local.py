from pathlib import Path
from uuid import uuid4


class LocalStorage:
    def __init__(self, root: str = "data/uploads") -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def save(self, organization_id: str, filename: str, content: bytes) -> str:
        safe_name = Path(filename).name
        key = f"{organization_id}/{uuid4()}-{safe_name}"
        path = self.root / key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return key

    def read(self, key: str) -> bytes:
        path = self.root / key
        if not path.is_file():
            raise FileNotFoundError(key)
        return path.read_bytes()

    def delete(self, key: str) -> None:
        path = self.root / key
        if path.is_file():
            path.unlink()
