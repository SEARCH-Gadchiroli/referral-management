# Copyright (c) 2026, SEARCH and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class RawPatientReferralData(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		additional_notes_raw: DF.LongText | None
		age_raw: DF.Data | None
		departments_raw: DF.Data | None
		father_name_raw: DF.Data | None
		gender_raw: DF.Data | None
		glific_contact_id: DF.Data | None
		opd_category_raw: DF.Data | None
		patient_name_raw: DF.Data | None
		patient_phone_raw: DF.Data | None
		patient_referral: DF.Link | None
		patient_taluka_raw: DF.Data | None
		reason_of_referral_raw: DF.LongText | None
		received_at: DF.Datetime | None
		referral_date_raw: DF.Data | None
		referred_doctor_raw: DF.Data | None
		referrer_latitude: DF.Float
		referrer_longitude: DF.Float
		referrer_village: DF.Data | None
		selected_phc: DF.Data | None
		specialist_opd_date_raw: DF.Data | None
		village_raw: DF.Data | None
		service_facility_type: DF.Data | None
		other_facility_raw: DF.Data | None
		referring_doctor_raw: DF.Data | None
		mmu_source: DF.Data | None
	# end: auto-generated types

	pass
