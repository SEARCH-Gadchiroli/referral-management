# Transliteration & Village Search Fixes — what changed and how to ship it

This note explains the ghost-match bug, how it was fixed, and the one-off
backfill that goes with it.

> **For how deployment actually works, see the deployment runbook in the
> ops-docs repository.** Production is a Docker Compose stack built from a
> container image — there is no bench on the server to `git pull` in. An
> earlier version of this file described a bare-metal `bench update` flow,
> which was never how this system was deployed. Section 3 below is now the
> corrected short form.

---

## 1. Do I need to run anything in Production to eliminate Ghost Matches?

### Short Answer:
**The ghost match bug is fixed completely in code.** Once the updated code is in the production image, the ghost matches stop immediately — no database changes needed.

### Why the Bug Happened in Code:
In the old code (`search_and_resolve_village` in `api.py`):
```python
name_mr = (v.village_name_marathi or "").strip().lower()
...
elif query in name_mr or name_mr in query:  # BUG HERE!
    score = 50
```
When a village record had no Marathi name (`village_name_marathi` was `None` or empty `""`):
`name_mr in query` evaluated to `"" in query`. In Python, `"" in "any_text"` is **always `True`**.
This caused records with missing Marathi names (e.g. `Made Mudholi (+ MademudholiTola)`) to receive a match score of `50` on **every single search query**, polluting the suggestion list.

### How it was Fixed in Code:
In the new code:
```python
if not name_eng and not name_mr:
    continue
...
elif name_mr and query in name_mr:
    score = 75
elif name_eng and query in name_eng:
    score = 75
```
Empty strings are now explicitly guarded. Even if a record has no Marathi name, it will never match unless its English name actually matches the query.

---

## 2. Recommended: Backfilling Missing Marathi Village Names in Production

Although empty records will no longer produce ghost matches, populating missing Marathi village names in your production database ensures that users searching specifically for those villages in Marathi can find them.

We have included a utility script: [`referral/populate_missing_marathi_villages.py`](referral/populate_missing_marathi_villages.py).

### How to Run in Production:

From the compose directory on the Arogyaswaraj EC2:

```bash
docker compose exec backend bench --site arogyaswaraj.searchforhealth.ngo \
  execute referral.populate_missing_marathi_villages.run
```

It calls Google Input Tools per village, so it is slow and needs outbound
network from the container. Run it once, then re-run the query in step 1 of
that script to confirm the count dropped.

### What it does:
1. Queries `tabVillage Profile` for any rows where `village_name_marathi` is `NULL` or empty.
2. Uses Google Input Tools to accurately transliterate the village name into Marathi.
3. Updates and commits the records.

---

## 3. Shipping this change

The full procedure, including rollback and the pre-deploy checklist, is in
**`runbooks/deployment.md`** in the ops-docs repository. In short:

### Step 1: Merge to `main`
Merge to `main` in `SEARCH-Gadchiroli/referral-management`. Pushing here
triggers no build on its own.

### Step 2: Build the image
Run the **Build & Push Container Image** workflow in
`SEARCH-Gadchiroli/Frappe-marley-doc`. It rebuilds with `no-cache`, re-cloning
every app in `custom/apps.json` at its pinned branch — that is how this change
reaches the image. Takes roughly 20–30 minutes.

### Step 3: Deploy on the Arogyaswaraj EC2
```bash
docker compose down
docker compose pull
docker compose up -d
```

### Step 4: Migrate
Applies `search_fields` and `title_field` to `Village Profile`, and updates the
`referred_doctor` Select options on `Patient Referral`:
```bash
docker compose exec backend bench --site arogyaswaraj.searchforhealth.ngo migrate
```

### Step 5: Backfill Marathi village names (recommended, not required)
```bash
docker compose exec backend bench --site arogyaswaraj.searchforhealth.ngo \
  execute referral.populate_missing_marathi_villages.run
```

### Step 6: Check it came up
```bash
docker compose ps
docker compose logs --tail=50 backend
```
Then search for a village in the portal and confirm the suggestion list is
clean.

**Snapshot `search-marley` before step 4.** This migration alters doctype
schemas, and a schema change does not roll back with the image.
