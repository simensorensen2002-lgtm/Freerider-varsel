"""Hertz Freerider-varsel: sjekker gratis flyttebiler i Norge og sender push til iPhone via ntfy.

Kjøres av GitHub Actions hvert 10. minutt. Husker hvilke biler som er varslet i seen.json,
så du får beskjed om hver bil bare én gang.

Miljøvariabler:
  NTFY_TOPIC   (påkrevd) ditt hemmelige ntfy-emne, f.eks. simen-freerider-8k3j2
  FROM_WORDS   hentested må inneholde ett av disse ordene (standard: kristiansand,kjevik)
  TO_WORDS     leveringssted må inneholde ett av disse ordene (standard: oslo,gardermoen)
  TEST         sett til 1 for å sende en testvarsling og avslutte
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

import requests

API_URL = "https://hertzfreerider.no/api/transport-routes/?country=NORWAY"
BOOK_URL = "https://hertzfreerider.no/no-no/"
SEEN_FILE = Path(__file__).with_name("seen.json")


def words(env_name, default):
    return [w.strip().lower() for w in os.getenv(env_name, default).split(",") if w.strip()]


FROM_WORDS = words("FROM_WORDS", "kristiansand,kjevik")
TO_WORDS = words("TO_WORDS", "oslo,gardermoen")


def send(topic, title, message, click=BOOK_URL):
    r = requests.post(
        "https://ntfy.sh/",
        json={"topic": topic, "title": title, "message": message, "click": click,
              "tags": ["red_car"], "priority": 4},
        timeout=15,
    )
    r.raise_for_status()


def fmt(ts):
    """'2026-12-18T08:00:00' -> 'fre 18.12 kl. 08:00'."""
    if not ts:
        return "?"
    try:
        d = datetime.fromisoformat(ts[:19])
    except ValueError:
        return ts
    days = ["man", "tir", "ons", "tor", "fre", "lør", "søn"]
    return f"{days[d.weekday()]} {d:%d.%m} kl. {d:%H:%M}"


def rides(payload):
    """Flater ut API-svaret (liste av stasjonspar, hver med 'routes') til én liste med biler."""
    for group in payload if isinstance(payload, list) else []:
        if not isinstance(group, dict):
            continue
        for r in group.get("routes") or []:
            if not isinstance(r, dict) or r.get("id") is None:
                continue
            pickup = r.get("pickupLocation") or {}
            dropoff = r.get("returnLocation") or {}
            yield {
                "id": str(r["id"]),
                "fra": (pickup.get("name") or group.get("pickupLocationName") or "").strip(),
                "til": (dropoff.get("name") or group.get("returnLocationName") or "").strip(),
                "bil": (r.get("carModel") or "Ukjent bil").strip(),
                "ledig": r.get("availableAt"),
                "retur": r.get("latestReturn"),
            }


def matches(ride):
    fra, til = ride["fra"].lower(), ride["til"].lower()
    return any(w in fra for w in FROM_WORDS) and any(w in til for w in TO_WORDS)


def main():
    topic = os.getenv("NTFY_TOPIC", "").strip()
    if not topic:
        sys.exit("NTFY_TOPIC mangler. Legg det inn som secret i GitHub.")

    if os.getenv("TEST") == "1":
        send(topic, "Freerider-varsel virker ✅", "Du får beskjed her når det dukker opp en bil Kristiansand → Oslo.")
        print("Testvarsling sendt.")
        return

    try:
        resp = requests.get(API_URL, headers={"Accept": "application/json",
                                              "User-Agent": "freerider-varsel (personlig bruk)"}, timeout=20)
        resp.raise_for_status()
        payload = resp.json()
    except Exception as e:  # ikke feil hele jobben; prøver igjen om 10 min
        print(f"Kunne ikke hente Freerider-listen: {e}")
        return

    all_rides = list(rides(payload))
    hits = [r for r in all_rides if matches(r)]
    seen = set(json.loads(SEEN_FILE.read_text())) if SEEN_FILE.exists() else set()
    new = [r for r in hits if r["id"] not in seen]
    print(f"{len(all_rides)} biler totalt, {len(hits)} på ruten, {len(new)} nye.")

    for r in new:
        send(topic,
             f"Gratis bil: {r['fra']} → {r['til']}",
             f"{r['bil']}\nLedig fra {fmt(r['ledig'])}\nLevert senest {fmt(r['retur'])}\nTrykk for å booke.")
        seen.add(r["id"])

    # Husk bare biler som fortsatt ligger ute, så filen ikke vokser for alltid
    current = {r["id"] for r in hits}
    SEEN_FILE.write_text(json.dumps(sorted(seen & current), indent=0) + "\n")


if __name__ == "__main__":
    main()
