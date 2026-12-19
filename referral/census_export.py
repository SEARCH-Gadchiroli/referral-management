"""
Background export of `Census Household` in Frappe's Data Import format.

Why: the desk's Data Export builds the whole file inside the web request and
queries every child table once per household, so a large census runs past
nginx's timeout (504).

What this does instead, in a background job:

- reads households in pages, and each child table once per page;
- writes the CSV layout Frappe's Data Import reads back: an "ID" column,
  child columns headed "Field (Child Table)", and each household's extra
  child rows on the lines below it with the household columns left empty;
- splits the output into CSV parts that each stay under the site's upload
  limit and never split a household across parts, so every part can be
  uploaded into Data Import on its own;
- puts the parts in one ZIP under private files and notifies the user.

The layout is written here, not by `frappe.core.doctype.data_import.exporter`,
because in Frappe 16 that exporter fails on this DocType's child tables with
"You do not have permission to access field: <Child>.parent". Headers and row
layout follow that exporter, so the files import the same way.

Nothing here is wired into hooks or other code: it runs only when someone
uses the list view's "Export All (Background)" menu item.
"""

import csv
import hashlib
import io
import json
import os
import zipfile

import frappe
from frappe import _
from frappe.core.api.file import get_max_file_size
from frappe.model import display_fieldtypes, get_permitted_fields, no_value_fields
from frappe.model import table_fields as table_fieldtypes
from frappe.utils import now_datetime

DOCTYPE = "Census Household"
PAGE_SIZE = 500  # households read per query round
PART_SHARE_OF_UPLOAD_LIMIT = 0.8  # headroom below the upload limit for each CSV part
BOM = b"\xef\xbb\xbf"  # UTF-8 BOM so Excel shows Marathi text; Data Import accepts it


@frappe.whitelist()
def start_census_household_export(filters: str | list | dict | None = None) -> dict:
	"""Queue the export for the current user. `filters` are the list view's filters.

	Returns {"queued": True} when a new export was queued, or
	{"queued": False, ...status} when this user already has one pending.
	"""
	frappe.permissions.can_export(DOCTYPE, raise_exception=True)

	pending = get_census_household_export_status()
	if pending["pending"]:
		return {"queued": False, **pending}

	if isinstance(filters, str):
		filters = json.loads(filters) if filters else None

	user = frappe.session.user
	frappe.enqueue(
		build_census_household_export,
		queue="long",
		timeout=2 * 60 * 60,
		job_id=_job_id(user),
		deduplicate=True,
		filters=filters,
		user=user,
	)
	return {"queued": True}


@frappe.whitelist()
def get_census_household_export_status() -> dict:
	"""Whether the current user has an export waiting or running.

	Returns {"pending": bool, "status": "queued" | "started" | None, "since": datetime str | None}.
	"since" is when it started running, or when it was queued if it has not started.
	"""
	from frappe.utils.background_jobs import get_job

	job = None
	try:
		job = get_job(_job_id(frappe.session.user))
	except Exception:
		# Redis unreachable: report "not pending" rather than break the list view
		frappe.log_error(title="Census Household export status check failed")

	status = job.get_status(refresh=False) if job else None
	status = getattr(status, "value", status)
	if status not in ("queued", "started"):
		return {"pending": False, "status": None, "since": None}

	since = job.started_at if status == "started" else job.enqueued_at
	return {"pending": True, "status": status, "since": _to_system_time(since)}


def _job_id(user: str) -> str:
	return f"census_household_export::{user}"


def _to_system_time(utc_dt) -> str | None:
	"""RQ stores times in UTC; show them in the site's time zone."""
	if not utc_dt:
		return None
	from frappe.utils import convert_utc_to_system_timezone

	return str(convert_utc_to_system_timezone(utc_dt).replace(tzinfo=None, microsecond=0))


def build_census_household_export(filters: list | dict | None = None, user: str | None = None) -> str:
	"""Write the ZIP of importable CSV parts and register it as a private File.

	Runs as the user who queued it, so only households that user may read are
	exported. Returns the file URL.
	"""
	user = user or frappe.session.user
	stamp = now_datetime().strftime("%Y%m%d-%H%M%S")
	file_name = f"census_household_export_{stamp}_{frappe.generate_hash(length=6)}.zip"
	path = frappe.get_site_path("private", "files", file_name)

	try:
		total = _write_zip(path, filters)
		file_doc = _register_file(path, file_name, user)
		frappe.db.commit()
	except Exception:
		frappe.db.rollback()
		if os.path.exists(path):
			os.remove(path)
		frappe.log_error(title="Census Household export failed")
		_notify(user, _("Census Household export failed. See the Error Log for details."))
		raise

	_notify(user, _("Census Household export is ready ({0} households).").format(total), file_doc)
	return file_doc.file_url


def _write_zip(path: str, filters) -> int:
	part_limit = int(get_max_file_size() * PART_SHARE_OF_UPLOAD_LIMIT)
	parent_fields, tables = _columns()
	header = _csv_bytes([_header(parent_fields, tables)])
	part_no = 0
	part = None
	in_part = 0  # households in the current part
	total = 0

	with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:

		def close_part():
			if part is not None:
				zf.writestr(f"census_household_part_{part_no:03d}.csv", part.getvalue())

		for names in _name_pages(filters):
			households = frappe.get_all(
				DOCTYPE,
				filters={"name": ["in", names]},
				fields=["name", *parent_fields],
				order_by="name asc",
			)
			children = {
				table_df.fieldname: _children_by_parent(table_df, child_fields, names)
				for table_df, child_fields in tables
			}

			for household in households:
				total += 1
				data = _csv_bytes(_household_rows(household, parent_fields, tables, children))
				# start a new part when this household would push the current one past
				# the limit; a part always holds at least one household
				if part is None or (in_part and part.tell() + len(data) > part_limit):
					close_part()
					part_no += 1
					in_part = 0
					part = io.BytesIO()
					part.write(BOM + header)
				part.write(data)
				in_part += 1

		if part is None:
			# no households matched: still give an importable (empty) template
			part_no = 1
			part = io.BytesIO(BOM + header)
		close_part()

	return total


def _columns():
	"""Fields to export: the household's, then each child table's.

	Same choice as Data Import's exporter with every field ticked: fields that
	store a value and that the user may read. Returns
	(parent_fieldnames, [(table_df, child_fieldnames), ...]).
	"""
	meta = frappe.get_meta(DOCTYPE)

	def exportable(doctype, parenttype=None):
		permitted = set(get_permitted_fields(doctype, parenttype=parenttype))
		return [
			df.fieldname
			for df in frappe.get_meta(doctype).fields
			if df.fieldtype not in (display_fieldtypes + no_value_fields) and df.fieldname in permitted
		]

	parent_fields = exportable(DOCTYPE)
	tables = [
		(df, exportable(df.options, parenttype=DOCTYPE))
		for df in meta.fields
		if df.fieldtype in table_fieldtypes
	]
	return parent_fields, tables


def _header(parent_fields, tables) -> list[str]:
	"""Column labels as Data Import's exporter writes them."""
	meta = frappe.get_meta(DOCTYPE)
	header = []

	def add(label, fallback):
		header.append(fallback if label in header else label)

	add(_("ID"), "name")
	for fieldname in parent_fields:
		add(_(meta.get_label(fieldname)), fieldname)

	for table_df, child_fields in tables:
		child_meta = frappe.get_meta(table_df.options)
		table_label = _(table_df.label or table_df.fieldname)
		add(f"{_('ID')} ({table_label})", f"{table_df.fieldname}.name")
		for fieldname in child_fields:
			add(
				f"{_(child_meta.get_label(fieldname))} ({table_label})",
				f"{table_df.fieldname}.{fieldname}",
			)
	return header


def _children_by_parent(table_df, child_fields, parent_names) -> dict[str, list]:
	"""All rows of one child table for a page of households, grouped by household.

	The households were already read through `get_list`, which applied the
	user's permissions; these rows belong to them only.
	"""
	rows = frappe.get_all(
		table_df.options,
		filters={"parent": ["in", parent_names], "parenttype": DOCTYPE, "parentfield": table_df.fieldname},
		fields=["parent", "name", *child_fields],
		order_by="parent asc, idx asc",
	)
	grouped = {}
	for row in rows:
		grouped.setdefault(row.parent, []).append(row)
	return grouped


def _household_rows(household, parent_fields, tables, children) -> list[list]:
	"""One household as Data Import rows: its values on the first row, and the
	n-th row of every child table on line n, household columns left empty."""
	child_rows = {df.fieldname: children[df.fieldname].get(household.name, []) for df, _f in tables}
	height = max([1, *(len(r) for r in child_rows.values())])
	rows = []
	for i in range(height):
		row = [household.name, *(household.get(f) for f in parent_fields)] if i == 0 else [""] * (1 + len(parent_fields))
		for table_df, child_fields in tables:
			table_rows = child_rows[table_df.fieldname]
			if i < len(table_rows):
				child = table_rows[i]
				row += [child.name, *(child.get(f) for f in child_fields)]
			else:
				row += [""] * (1 + len(child_fields))
		rows.append(row)
	return rows


def _name_pages(filters):
	"""Yield lists of household names the user may read, in name order,
	PAGE_SIZE at a time (keyset paging, so later pages are as fast as the first)."""
	base = _as_filter_list(filters)
	last = None
	while True:
		page_filters = base + ([[DOCTYPE, "name", ">", last]] if last else [])
		names = frappe.get_list(
			DOCTYPE,
			filters=page_filters,
			pluck="name",
			order_by="name asc",
			limit_page_length=PAGE_SIZE,
		)
		if not names:
			return
		yield names
		if len(names) < PAGE_SIZE:
			return
		last = names[-1]


def _csv_bytes(rows) -> bytes:
	buf = io.StringIO()
	csv.writer(buf, lineterminator="\n").writerows(["" if v is None else v for v in row] for row in rows)
	return buf.getvalue().encode("utf-8")


def _as_filter_list(filters) -> list:
	if not filters:
		return []
	if isinstance(filters, dict):
		return [
			[DOCTYPE, key, *(value if isinstance(value, list | tuple) else ["=", value])]
			for key, value in filters.items()
		]
	return list(filters)


def _md5_of(path: str) -> str:
	"""Same hash as frappe's get_content_hash, read in chunks to spare memory."""
	digest = hashlib.md5(usedforsecurity=False)  # nosec: identity, not security
	with open(path, "rb") as f:
		for chunk in iter(lambda: f.read(1024 * 1024), b""):
			digest.update(chunk)
	return digest.hexdigest()


def _register_file(path: str, file_name: str, user: str):
	"""Create the File record for a ZIP already written to private files.

	The ZIP can be larger than the upload limit, which `File.save_file` would
	refuse, so the file is written first and only registered here.
	"""
	file_doc = frappe.get_doc(
		{
			"doctype": "File",
			"file_name": file_name,
			"file_url": f"/private/files/{file_name}",
			"is_private": 1,
			"file_size": os.path.getsize(path),
			# File only deletes the file from disk when its record has a content hash
			"content_hash": _md5_of(path),
		}
	)
	file_doc.flags.copy_from_existing_file = True
	file_doc.owner = user
	file_doc.insert(ignore_permissions=True)
	return file_doc


def _notify(user: str, subject: str, file_doc=None) -> None:
	try:
		# tells an open Census Household list to drop its "export in progress" line;
		# sent first so a failure below cannot leave that line showing
		frappe.publish_realtime(
			"census_household_export_done", {"ok": bool(file_doc)}, user=user, after_commit=False
		)
	except Exception:
		frappe.log_error(title="Census Household export notification failed")

	try:
		link = f'<a href="{file_doc.file_url}" target="_blank">{file_doc.file_name}</a>' if file_doc else ""
		frappe.get_doc(
			{
				"doctype": "Notification Log",
				"for_user": user,
				"type": "Alert",
				"subject": subject,
				"document_type": "File" if file_doc else None,
				"document_name": file_doc.name if file_doc else None,
				"email_content": link or None,
			}
		).insert(ignore_permissions=True)
		frappe.db.commit()
		frappe.publish_realtime(
			"msgprint",
			{"message": f"{subject} {link}".strip(), "title": _("Census Household Export")},
			user=user,
			after_commit=False,
		)
	except Exception:
		# a failed notification must not undo a finished export
		frappe.log_error(title="Census Household export notification failed")
