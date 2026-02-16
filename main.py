#!/usr/bin/env python3

import requests
import argparse
import concurrent.futures
import time
from tqdm import tqdm

# ===== DEFAULT CONFIG =====
DEFAULT_URL = "http://localhost:8096"
DEFAULT_DELAY = 0.1
DEFAULT_WORKERS = 6
# ==========================


def get_all_people(session, url):
    r = session.get(
        f"{url}/Persons",
        params={"Recursive": "true", "Fields": "PrimaryImageAspectRatio"},
    )
    r.raise_for_status()
    return r.json()["Items"]


def missing_thumbnail(person):
    # Jellyfin returns None or missing aspect ratio if no image
    return person.get("PrimaryImageAspectRatio") is None


def refresh_person(session, base_url, person, delay, dry_run):
    pid = person["Id"]
    name = person.get("Name", "Unknown")

    if dry_run:
        return f"[DRY] {name}"

    params = {
        "MetadataRefreshMode": "FullRefresh",
        "ImageRefreshMode": "FullRefresh",
        "ReplaceAllMetadata": "false",
        "ReplaceAllImages": "true",
    }

    r = session.post(f"{base_url}/Items/{pid}/Refresh", params=params)

    time.sleep(delay)

    if r.status_code == 204:
        return f"✔ {name}"
    return f"✖ {name} ({r.status_code})"


def main():
    parser = argparse.ArgumentParser(
        description="Refresh Jellyfin people missing thumbnails"
    )
    parser.add_argument("--url", default=DEFAULT_URL)
    parser.add_argument("--api-key", required=True)
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    parser.add_argument("--delay", type=float, default=DEFAULT_DELAY)
    parser.add_argument("--dry-run", action="store_true")

    args = parser.parse_args()

    session = requests.Session()
    session.headers.update({"X-Emby-Token": args.api_key})

    print("Fetching people list...")
    people = get_all_people(session, args.url)

    missing = [p for p in people if missing_thumbnail(p)]

    print(f"Total people: {len(people)}")
    print(f"Missing thumbnails: {len(missing)}")

    if not missing:
        print("Nothing to refresh.")
        return

    print(
        f"\nStarting {'dry run' if args.dry_run else 'refresh'} "
        f"with {args.workers} workers...\n"
    )

    results = []

    with concurrent.futures.ThreadPoolExecutor(
        max_workers=args.workers
    ) as executor:
        futures = [
            executor.submit(
                refresh_person,
                session,
                args.url,
                person,
                args.delay,
                args.dry_run,
            )
            for person in missing
        ]

        for future in tqdm(
            concurrent.futures.as_completed(futures),
            total=len(futures),
            desc="Processing",
        ):
            results.append(future.result())

    print("\nDone.")
    print("\nSample results:")
    for line in results[:10]:
        print(line)


if __name__ == "__main__":
    main()
