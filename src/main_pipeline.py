import os
import uuid
import json
import requests
import hashlib
import imagehash
from PIL import Image
from datetime import datetime

from fetch_openverse import fetch_assets
from license_verifier import license_allowed, verify_source
from qc_checks import check_resolution, blur_check
from safety_check import run_safety
from embedder import generate_embedding

ASSET_DIR = "data/assets/image/openverse"
META_DIR = "data/metadata/openverse"
REPORT_PATH = "reports/ingestion_report.txt"

seen_hashes = set()

queries = [
    "nature",
    "mountain",
    "ocean",
    "forest",
    "sky",
    "city",
    "landscape",
    "animals",
    "travel",
    "architecture",
    "technology",
    "food",
    "river",
    "sunset"
]


def compute_sha256(path):

    sha = hashlib.sha256()

    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha.update(chunk)

    return sha.hexdigest()


def is_duplicate(path):

    try:
        img = Image.open(path)
        ph = imagehash.phash(img)

        if ph in seen_hashes:
            return True

        seen_hashes.add(ph)

        return False

    except:
        return False


def run():

    report = {
        "Attempted": 0,
        "Ingested": 0,
        "LICENSE_FAIL": 0,
        "QC_FAIL": 0,
        "SAFETY_BLOCK": 0,
        "DOWNLOAD_FAIL": 0,
        "VERIFY_REQUIRED": 0,
        "DUPLICATE": 0
    }

    for query in queries:

        print(f"\nSearching query: {query}")

        for page in range(1, 60):

            if report["Ingested"] >= 1100:
                break

            assets = fetch_assets(query=query, page=page)

            if not assets:
                break

            for item in assets:

                if report["Ingested"] >= 1100:
                    break

                report["Attempted"] += 1

                license_code = item.get("license")

                if not license_allowed(license_code):
                    report["LICENSE_FAIL"] += 1
                    continue

                source_url = item.get("url")

                confidence = verify_source(source_url)

                if confidence == "low":
                    report["VERIFY_REQUIRED"] += 1

                asset_id = str(uuid.uuid4())

                folder = os.path.join(ASSET_DIR, asset_id)

                os.makedirs(folder, exist_ok=True)

                img_url = item.get("url")

                img_path = os.path.join(folder, "original.jpg")

                try:
                    img_data = requests.get(img_url, timeout=10).content

                    with open(img_path, "wb") as f:
                        f.write(img_data)

                except:
                    report["DOWNLOAD_FAIL"] += 1
                    continue

                if not check_resolution(img_path):
                    report["QC_FAIL"] += 1
                    continue

                if not blur_check(img_path):
                    report["QC_FAIL"] += 1
                    continue

                if is_duplicate(img_path):
                    report["DUPLICATE"] += 1
                    continue

                safety = run_safety()

                if safety == "block":
                    report["SAFETY_BLOCK"] += 1
                    continue

                embedding = generate_embedding(img_path)

                checksum = compute_sha256(img_path)

                attribution_required = False
                attribution_text = None

                if license_code in ["by", "by-sa"]:
                    attribution_required = True
                    creator = item.get("creator", "unknown")
                    attribution_text = f"Photo by {creator} via Openverse ({license_code})"

                metadata = {

                    "asset_id": asset_id,
                    "asset_type": "image",
                    "source": "openverse",
                    "source_asset_id": item.get("id"),
                    "source_page_url": source_url,
                    "retrieved_at": str(datetime.utcnow()),

                    "license_code": license_code,
                    "license_url": item.get("license_url"),
                    "license_confidence": confidence,
                    "attribution_required": attribution_required,
                    "attribution_text": attribution_text,

                    "storage_mode": "owned",
                    "download_url": img_url,
                    "stored_path": img_path,
                    "checksum_sha256": checksum,

                    "qc_status": "pass",
                    "qc_reasons": [],
                    "safety_status": safety,
                    "safety_scores": {},

                    "embedding_vector": embedding
                }

                meta_path = os.path.join(META_DIR, f"{asset_id}.json")

                with open(meta_path, "w") as f:
                    json.dump(metadata, f, indent=4)

                report["Ingested"] += 1

                print(f"Ingested {report['Ingested']} assets")

        if report["Ingested"] >= 1100:
            break

    os.makedirs("reports", exist_ok=True)

    with open(REPORT_PATH, "w") as f:

        f.write("Ingestion Report\n")
        f.write("----------------\n\n")

        f.write(f"Attempted: {report['Attempted']}\n")
        f.write(f"Ingested: {report['Ingested']}\n\n")

        f.write("Rejected:\n")

        f.write(f"LICENSE_FAIL: {report['LICENSE_FAIL']}\n")
        f.write(f"QC_FAIL: {report['QC_FAIL']}\n")
        f.write(f"SAFETY_BLOCK: {report['SAFETY_BLOCK']}\n")
        f.write(f"DOWNLOAD_FAIL: {report['DOWNLOAD_FAIL']}\n")
        f.write(f"VERIFY_REQUIRED: {report['VERIFY_REQUIRED']}\n")
        f.write(f"DUPLICATE: {report['DUPLICATE']}\n")

    print("\nPipeline finished.")
    print("Ingestion report generated.")


if __name__ == "__main__":
    run()