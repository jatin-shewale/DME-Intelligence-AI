from pathlib import Path


def main() -> None:
    manifest = Path("data/manifests/dataset_provenance.json")
    if not manifest.exists():
        raise SystemExit("Reference import blocked: data/manifests/dataset_provenance.json is required.")
    print("Reference manifest found. Implemented official source importers must validate checksums before loading.")


if __name__ == "__main__":
    main()
