# Openverse Ingestion Connector

## Project Overview

This project implements a **local-first ingestion connector for Openverse** to build a legally compliant, high-quality asset repository for the **IncuBrix Video Module**.

The connector discovers assets from Openverse, validates licensing, performs automated quality and safety checks, generates semantic embeddings, and stores both assets and metadata locally.

The system is designed to be **local-first now and cloud-ready later**.

---

# Objectives

The connector performs the following tasks:

* Discover assets from Openverse using search queries
* Validate licenses using an allowlist
* Verify license confidence from the original source
* Download legally permitted assets
* Run automated quality control checks
* Perform safety classification
* Detect duplicate images using pHash
* Generate image embeddings for semantic search
* Store assets and structured metadata locally
* Produce an ingestion report summarizing results

---

# License Allowlist

Only the following licenses are accepted:

* Public Domain (PDM)
* CC0
* CC BY
* CC BY-SA

Any asset outside this allowlist is rejected.

---

# System Architecture

Pipeline stages:

1. **Asset Discovery**

   * Query Openverse API
   * Use pagination and multiple queries

2. **License Validation**

   * Check license against allowlist
   * Verify source page accessibility

3. **Download & Storage**

   * Download original image
   * Store locally with unique UUID

4. **Quality Control**

   * Resolution check (minimum 512px)
   * Blur detection
   * Duplicate detection using perceptual hash

5. **Safety Check**

   * Classify content as:

     * allow
     * needs_review
     * block

6. **Embedding Generation**

   * Use CLIP image model
   * Generate vector embedding for semantic search

7. **Metadata Generation**

   * Store licensing, attribution, storage details, QC status, and embeddings

8. **Reporting**

   * Generate ingestion report summarizing results

---

# Project Structure

```
openverse_connector
│
├── src
│   ├── fetch_openverse.py
│   ├── license_verifier.py
│   ├── qc_checks.py
│   ├── safety_check.py
│   ├── embedder.py
│   └── main_pipeline.py
│
├── data
│   ├── assets
│   │   └── image
│   │       └── openverse
│   │           └── {asset_id}
│   │               └── original.jpg
│   │
│   └── metadata
│       └── openverse
│           └── {asset_id}.json
│
├── reports
│   └── ingestion_report.txt
│
├── sample_metadata
│   └── 20 metadata JSON samples
│
└── README.md
```

---

# Metadata Structure

Each asset generates a structured metadata file:

Example:

```json
{
  "asset_id": "uuid",
  "asset_type": "image",
  "source": "openverse",
  "source_asset_id": "12345",
  "source_page_url": "original page",
  "retrieved_at": "timestamp",

  "license_code": "by",
  "license_url": "license link",
  "license_confidence": "med",

  "attribution_required": true,
  "attribution_text": "Photo by Author via Openverse",

  "storage_mode": "owned",
  "download_url": "image url",
  "stored_path": "data/assets/.../original.jpg",
  "checksum_sha256": "hash",

  "qc_status": "pass",
  "qc_reasons": [],
  "safety_status": "allow",

  "embedding_vector": [ ... ]
}
```

---

# Ingestion Results

Final ingestion statistics:

```
Attempted: 1390
Ingested: 1100

Rejected:
LICENSE_FAIL: 0
QC_FAIL: 282
SAFETY_BLOCK: 0
DOWNLOAD_FAIL: 0
VERIFY_REQUIRED: 17
DUPLICATE: 8
```

---

# Installation

Create virtual environment:

```
python -m venv .venv
```

Activate environment:

```
.venv\Scripts\activate
```

Install dependencies:

```
pip install requests pillow opencv-python imagehash sentence-transformers tqdm
```

---

# Running the Pipeline

Run the ingestion pipeline:

```
python src/main_pipeline.py
```

The pipeline will:

* discover Openverse assets
* filter licenses
* download images
* run QC checks
* detect duplicates
* generate embeddings
* store metadata
* produce ingestion report

---

# Output

Assets stored in:

```
data/assets/image/openverse/
```

Metadata stored in:

```
data/metadata/openverse/
```

Ingestion report:

```
reports/ingestion_report.txt
```

Sample metadata files:

```
sample_metadata/
```

---

# Demo

The demo video shows:

* search queries
* retrieved assets
* metadata including license and attribution
* ingestion report

---

# Technologies Used

* Python
* Openverse API
* OpenCV
* Pillow
* ImageHash
* Sentence Transformers (CLIP)
* Git & GitHub

---

# Author

Miruthula K
Engineering Student
