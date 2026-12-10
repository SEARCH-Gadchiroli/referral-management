"""
Census identity matching, shared by every app on this site.

`Census Household` and `Census Family Member` live in this app, so the one
implementation lives here too. Call `get_census_matches()` rather than writing
another matcher: a confidence score only means something if every programme
produces it the same way.
"""

import frappe


def get_census_matches(
	patient_name: str | None,
	village: str | None,
	father_name: str | None = None,
	gender: str | None = None,
	age: int | None = None,
	age_tolerance: int = 0,
) -> list[dict]:
	"""
	Find `Census Family Member` records that could be this patient.

	`village` is a `Village Profile` name, which is what `Census Household.village`
	holds. Matching never leaves the village.

	`age_tolerance` widens the age test — 0 means the ages must be equal. Raise it
	only with a reason; a wider window pulls siblings into the 100% tier.

	Returns the candidates sorted by confidence, highest first. Saves nothing.
	"""
	if not village or not patient_name:
		return []

	name_parts = patient_name.strip().split()
	patient_first = name_parts[0] if name_parts else ""

	# Father's name from its own field where there is one, else the second word
	# of the full name — see the Marathi naming assumption in the docs.
	father = father_name.strip() if father_name else (name_parts[1] if len(name_parts) > 1 else "")
	patient_father_first = father.split()[0].lower() if father else ""

	# Census stores gender as a Link to Gender Master, not as the label.
	gender_name = (
		frappe.db.get_value("Gender Master", {"gender_name": gender}, "name") if gender else None
	)

	households = frappe.get_all(
		"Census Household", filters={"village": village}, fields=["name", "caste_of_head"]
	)
	if not households:
		return []

	household_caste_map = {h.name: h.caste_of_head for h in households}

	query = """
		SELECT
			cfm.name,
			cfm.identification_number,
			cfm.member_name,
			cfm.age,
			cfm.gender,
			cfm.parent as household
		FROM `tabCensus Family Member` cfm
		WHERE cfm.parent IN %(households)s
		AND cfm.member_name LIKE %(first_name)s
	"""
	params = {
		"households": list(household_caste_map.keys()),
		"first_name": f"{patient_first}%",
	}

	if gender_name:
		query += " AND cfm.gender = %(gender)s"
		params["gender"] = gender_name

	matched_members = frappe.db.sql(query, params, as_dict=True)
	if not matched_members:
		return []

	results = []
	for m in matched_members:
		m_parts = m.member_name.split() if m.member_name else []
		m_first = m_parts[0].lower() if m_parts else ""
		m_father = m_parts[1].lower() if len(m_parts) > 1 else ""

		gender_display = (
			frappe.db.get_value("Gender Master", m.gender, "gender_name") or "" if m.gender else ""
		)

		id_num = m.identification_number or 1

		first_match = m_first == patient_first.lower()
		father_match = bool(patient_father_first) and m_father == patient_father_first
		if age_tolerance:
			age_match = m.age is not None and age is not None and abs(m.age - age) <= age_tolerance
		else:
			age_match = m.age == age

		if first_match and father_match and age_match:
			confidence = 100.0
		elif first_match and father_match:
			confidence = 95.0
		elif first_match and age_match:
			confidence = 80.0
		elif first_match:
			confidence = 70.0
		else:
			confidence = 50.0

		results.append(
			{
				"household": m.household,
				"member_id": f"{m.household}-{id_num}",
				"identification_number": id_num,
				"member_name": m.member_name,
				"member_first_name": m_first.title(),
				"member_father_name": m_father.title(),
				"age": m.age or 0,
				"gender": gender_display,
				"village": village,
				"confidence": confidence,
				"caste": household_caste_map.get(m.household, ""),
			}
		)

	results.sort(key=lambda x: x["confidence"], reverse=True)
	return results
