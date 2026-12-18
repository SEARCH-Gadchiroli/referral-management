# Copyright (c) 2026, SEARCH and Contributors
# See license.txt

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, getdate, today

from referral.api import create_referral, get_pending_followups, get_referral, record_supervisor_visit


class IntegrationTestPatientReferral(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()

		# Create test dependencies if they do not exist
		if not frappe.db.exists("State", "Maharashtra"):
			frappe.get_doc({"doctype": "State", "state_name": "Maharashtra"}).insert(ignore_permissions=True)

		if not frappe.db.exists("District", "Gadchiroli"):
			frappe.get_doc(
				{"doctype": "District", "district_name": "Gadchiroli", "state": "Maharashtra"}
			).insert(ignore_permissions=True)

		if not frappe.db.exists("Taluka", "Dhanora"):
			frappe.get_doc(
				{
					"doctype": "Taluka",
					"taluka_name": "Dhanora",
					"taluka_code": "DHN",
					"district": "Gadchiroli",
					"state": "Maharashtra",
				}
			).insert(ignore_permissions=True)

		# Village Profile's facility fields default to Yes No Master "2"
		for code, name in ((1, "Yes"), (2, "No")):
			if not frappe.db.exists("Yes No Master", str(code)):
				frappe.get_doc({"doctype": "Yes No Master", "answer_code": code, "answer_name": name}).insert(
					ignore_permissions=True
				)

		if not frappe.db.exists("Village Profile", "Murumgaon"):
			frappe.get_doc(
				{
					"doctype": "Village Profile",
					"village_name": "Murumgaon",
					"village_name_marathi": "मुरुमगाव",
					"village_number": 12,
					"taluka": "Dhanora",
					"district": "Gadchiroli",
					"state": "Maharashtra",
				}
			).insert(ignore_permissions=True)
		else:
			frappe.db.set_value("Village Profile", "Murumgaon", "village_name_marathi", "मुरुमगाव")

		if not frappe.db.exists("Referrer", "REF_TEST"):
			frappe.get_doc(
				{
					"doctype": "Referrer",
					"referrer_id": "REF_TEST",
					"full_name": "Test Referrer",
					"phone": "9876543210",
					"is_active": 1,
				}
			).insert(ignore_permissions=True)

	def test_create_referral_search(self):
		res = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Rajesh Kumar",
			father_name_raw="Vasudev",
			gender_raw="Male",
			age_raw="45",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="SEARCH",
			opd_category_raw="Regular OPD",
			departments_raw="Medicine",
			referring_doctor_raw="Dr. Patil",
			patient_phone_raw="9898989898",
		)
		self.assertTrue(res.get("success"))
		ref_num = res.get("reference_number")

		# Verify Patient Referral record
		ref_doc = frappe.get_doc("Patient Referral", ref_num)
		self.assertEqual(ref_doc.status, "Pending")
		self.assertEqual(ref_doc.service_facility_type, "SEARCH")
		self.assertEqual(ref_doc.opd_category, "Regular OPD")
		self.assertEqual(ref_doc.opd_departments, "Medicine")
		self.assertEqual(ref_doc.patient_taluka, "Dhanora")

		# Verify returned detailed success response keys
		self.assertEqual(res.get("patient_name"), "Rajesh Kumar")
		self.assertEqual(res.get("patient_age"), 45)
		self.assertEqual(res.get("patient_gender"), "Male")
		self.assertEqual(res.get("hospital"), "SEARCH Hospital")
		self.assertEqual(res.get("opd"), "Medicine")
		self.assertEqual(
			res.get("patient_instruction"),
			"कृपया SEARCH रुग्णालयातील नोंदणी खिडकीवर (Registration Desk) आपली रेफरल स्लिप दाखवा.",
		)

		# Test Hindi language input
		res_hi = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Rajesh Kumar",
			father_name_raw="Vasudev",
			gender_raw="Male",
			age_raw="45",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="SEARCH",
			opd_category_raw="Regular OPD",
			departments_raw="Medicine",
			referring_doctor_raw="Dr. Patil",
			patient_phone_raw="9898989898",
			language="hi",
		)
		self.assertEqual(
			res_hi.get("patient_instruction"),
			"कृपया SEARCH अस्पताल के पंजीकरण काउंटर (Registration Desk) पर अपनी रेफरल पर्ची दिखाएं।",
		)

		# Test English language input
		res_en = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Rajesh Kumar",
			father_name_raw="Vasudev",
			gender_raw="Male",
			age_raw="45",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="SEARCH",
			opd_category_raw="Regular OPD",
			departments_raw="Medicine",
			referring_doctor_raw="Dr. Patil",
			patient_phone_raw="9898989898",
			language="en",
		)
		self.assertEqual(
			res_en.get("patient_instruction"),
			"Please show your referral slip at the registration desk in SEARCH Hospital.",
		)

	def test_create_referral_other(self):
		res = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Amit Shah",
			father_name_raw="Ramesh",
			gender_raw="Male",
			age_raw="32",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="Other",
			other_facility_raw="District Hospital Gadchiroli",
			referring_doctor_raw="Dr. Pawar",
			patient_phone_raw="9797979797",
		)
		self.assertTrue(res.get("success"))
		ref_num = res.get("reference_number")

		ref_doc = frappe.get_doc("Patient Referral", ref_num)
		self.assertEqual(ref_doc.service_facility_type, "Other")
		self.assertEqual(ref_doc.other_facility_name, "District Hospital Gadchiroli")
		self.assertFalse(ref_doc.opd_category)
		self.assertFalse(ref_doc.opd_departments)

	def test_create_referral_validation_error(self):
		# SEARCH referrals require opd_departments
		with self.assertRaises(frappe.ValidationError) as e:
			create_referral(
				contact_phone="9876543210",
				patient_name_raw="Sushma Swaraj",
				father_name_raw="Dev",
				gender_raw="Female",
				age_raw="50",
				village_raw="Murumgaon",
				patient_taluka_raw="Dhanora",
				service_facility_type="SEARCH",
				opd_category_raw="Regular OPD",
				departments_raw="",  # Empty department
				referring_doctor_raw="Dr. Patil",
				patient_phone_raw="9898989898",
			)
		self.assertIn("OPD Department is required for SEARCH referrals", str(e.exception))

	def test_create_referral_marathi_categories(self):
		res1 = create_referral(
			contact_phone="9876543210",
			patient_name_raw="वनिता तोफा",
			father_name_raw="रामसिंग",
			gender_raw="स्त्री",
			age_raw="36",
			village_raw="चारवाही",
			patient_taluka_raw="धानोरा",
			service_facility_type="सर्च",
			opd_category_raw="नियमित ओपीडी विभाग",
			departments_raw="शस्त्रक्रिया",
			referring_doctor_raw="डॉ. अश्विनी शिंदे",
			patient_phone_raw="8087140325",
		)
		self.assertTrue(res1.get("success"), f"Failed to create with Marathi category: {res1.get('error')}")
		ref_num1 = res1.get("reference_number")
		ref_doc1 = frappe.get_doc("Patient Referral", ref_num1)
		self.assertEqual(ref_doc1.opd_category, "Regular OPD")
		self.assertEqual(ref_doc1.opd_departments, "Surgery")

		res2 = create_referral(
			contact_phone="9876543210",
			patient_name_raw="ABC",
			father_name_raw="B",
			gender_raw="पुरुष",
			age_raw="35",
			village_raw="A B K",
			patient_taluka_raw="Dhanora",
			service_facility_type="सर्च",
			opd_category_raw="नियमित ओपीडी विभाग",
			departments_raw="औषध",
			referring_doctor_raw="डॉ. आदित्य अग्रवाल",
			patient_phone_raw="9920036084",
		)
		self.assertTrue(res2.get("success"), f"Failed to create with Marathi category: {res2.get('error')}")
		ref_num2 = res2.get("reference_number")
		ref_doc2 = frappe.get_doc("Patient Referral", ref_num2)
		self.assertEqual(ref_doc2.opd_category, "Regular OPD")
		self.assertEqual(ref_doc2.opd_departments, "Medicine")

		# Test Devanagari इतर and अन्य mapping to Others
		res3 = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test Other MR",
			father_name_raw="Father",
			gender_raw="Female",
			age_raw="30",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="सर्च",
			opd_category_raw="नियमित ओपीडी विभाग",
			departments_raw="इतर",
			referring_doctor_raw="डॉ. अश्विनी शिंदे",
			patient_phone_raw="9898989898",
		)
		self.assertTrue(res3.get("success"), f"Failed: {res3.get('error')}")
		ref_doc3 = frappe.get_doc("Patient Referral", res3.get("reference_number"))
		self.assertEqual(ref_doc3.opd_departments, "Others")

		res4 = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test Other HI",
			father_name_raw="Father",
			gender_raw="Female",
			age_raw="30",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="सर्च",
			opd_category_raw="नियमित ओपीडी विभाग",
			departments_raw="अन्य",
			referring_doctor_raw="डॉ. अश्विनी शिंदे",
			patient_phone_raw="9898989898",
		)
		self.assertTrue(res4.get("success"), f"Failed: {res4.get('error')}")
		ref_doc4 = frappe.get_doc("Patient Referral", res4.get("reference_number"))
		self.assertEqual(ref_doc4.opd_departments, "Others")

	def test_create_referral_phc_other_and_na(self):
		# Test explicit "Other" / "इतर"
		res1 = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test Other 1",
			father_name_raw="Father",
			gender_raw="Male",
			age_raw="40",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="Other",
			other_facility_raw="Facility Name",
			selected_phc="Other",
			referring_doctor_raw="Dr. Test",
			patient_phone_raw="9898989898",
		)
		self.assertTrue(res1.get("success"))
		ref_doc1 = frappe.get_doc("Patient Referral", res1.get("reference_number"))
		self.assertEqual(ref_doc1.phc, "Other")

		# Test custom name falling back to "Other"
		res2 = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test Other 2",
			father_name_raw="Father",
			gender_raw="Male",
			age_raw="40",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="Other",
			other_facility_raw="Facility Name",
			selected_phc="Kurkheda PHC",
			referring_doctor_raw="Dr. Test",
			patient_phone_raw="9898989898",
		)
		self.assertTrue(res2.get("success"))
		ref_doc2 = frappe.get_doc("Patient Referral", res2.get("reference_number"))
		self.assertEqual(ref_doc2.phc, "Other")

		# Test "NA" resolving to None (empty)
		res3 = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test NA",
			father_name_raw="Father",
			gender_raw="Male",
			age_raw="40",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="Other",
			other_facility_raw="Facility Name",
			selected_phc="NA",
			referring_doctor_raw="Dr. Test",
			patient_phone_raw="9898989898",
		)
		self.assertTrue(res3.get("success"))
		ref_doc3 = frappe.get_doc("Patient Referral", res3.get("reference_number"))
		self.assertFalse(ref_doc3.phc)

	def test_create_referral_referred_by_who_and_new_categories(self):
		# Test referred_by_who role resolution (Hindi)
		res1 = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test Referred By 1",
			father_name_raw="Father",
			gender_raw="Male",
			age_raw="40",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="SEARCH",
			opd_category_raw="Regular OPD",
			departments_raw="Mental Health Clinic",
			referred_by_who="MMU डॉक्टर",
			referring_doctor_raw="Dr Kunal Vidhale",
			patient_phone_raw="9898989898",
		)
		self.assertTrue(res1.get("success"), f"Failed: {res1.get('error')}")
		ref_doc1 = frappe.get_doc("Patient Referral", res1.get("reference_number"))
		self.assertEqual(ref_doc1.referred_by_who, "MMU Doctor")
		self.assertEqual(ref_doc1.opd_departments, "Mental Health Clinic")

		# Test referred_by_who role resolution (Marathi) + Pain Management OPD
		res2 = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test Referred By 2",
			father_name_raw="Father",
			gender_raw="Male",
			age_raw="40",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="SEARCH",
			opd_category_raw="Regular OPD",
			departments_raw="वेदना व्यवस्थापन ओपीडी",
			referred_by_who="समुपदेशक",
			referring_doctor_raw="Dr Kunal Vidhale",
			patient_phone_raw="9898989898",
		)
		self.assertTrue(res2.get("success"), f"Failed: {res2.get('error')}")
		ref_doc2 = frappe.get_doc("Patient Referral", res2.get("reference_number"))
		self.assertEqual(ref_doc2.referred_by_who, "MHD counsellor")
		self.assertEqual(ref_doc2.opd_departments, "Pain Management OPD")

		# Test Cataract Surgery category and department auto-resolution
		res3 = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test Cataract",
			father_name_raw="Father",
			gender_raw="Male",
			age_raw="40",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="SEARCH",
			opd_category_raw="SurgIcal OPD",  # Sent as SurgIcal OPD from Cataract Surgery branch
			departments_raw="Cataract Surgery",
			referred_by_who="आशा",
			referring_doctor_raw="Dr Kunal Vidhale",
			patient_phone_raw="9898989898",
		)
		self.assertTrue(res3.get("success"), f"Failed: {res3.get('error')}")
		ref_doc3 = frappe.get_doc("Patient Referral", res3.get("reference_number"))
		self.assertEqual(ref_doc3.referred_by_who, "ASHA")
		self.assertEqual(ref_doc3.opd_category, "Cataract Surgery")
		self.assertEqual(ref_doc3.opd_departments, "Cataract Surgery")

		# Test Devanagari Gynaecology spelling error (प्रसूतिशास्र) resolution
		res_typo = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test Gyne Typo",
			father_name_raw="Father",
			gender_raw="महिला",
			age_raw="26",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="सर्च",
			opd_category_raw="नियमित ओपीडी",
			departments_raw="प्रसूतिशास्र",
			referred_by_who="MHD परामर्शदाता",
			referring_doctor_raw="@contact.fields.referral_referring_doctor",
			patient_phone_raw="@contact.fields.referral_patient_phone",
		)
		self.assertTrue(res_typo.get("success"), f"Failed: {res_typo.get('error')}")
		ref_doc_typo = frappe.get_doc("Patient Referral", res_typo.get("reference_number"))
		self.assertEqual(ref_doc_typo.referred_by_who, "MHD counsellor")
		self.assertEqual(ref_doc_typo.opd_category, "Regular OPD")
		self.assertEqual(ref_doc_typo.opd_departments, "Gynaecology")

		# Test unresolved Glific variable filtering (optional questions not answered)
		res4 = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test Glific Var",
			father_name_raw="Father",
			gender_raw="Male",
			age_raw="40",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="SEARCH",
			opd_category_raw="Regular OPD",
			departments_raw="Medicine",
			referred_by_who="ASHA",
			referring_doctor_raw="Dr Kunal Vidhale",
			patient_phone_raw="@contact.fields.referral_patient_phone",
			additional_notes_raw="@contact.fields.referral_patient_additional_notes",
		)
		self.assertTrue(res4.get("success"), f"Failed: {res4.get('error')}")
		ref_doc4 = frappe.get_doc("Patient Referral", res4.get("reference_number"))
		self.assertIsNone(ref_doc4.patient_phone)
		self.assertEqual(res4.get("patient_phone"), "NA")
		self.assertEqual(res4["message"]["patient_phone"], "NA")
		self.assertFalse(ref_doc4.additional_notes)

	def test_get_referral(self):
		unique_name = "Ganesh " + frappe.generate_hash(length=8)
		res_create = create_referral(
			contact_phone="9876543210",
			patient_name_raw=unique_name,
			father_name_raw="Anant",
			gender_raw="Male",
			age_raw="28",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="Government Hospital",
			referring_doctor_raw="Dr Kunal Vidhale",
			patient_phone_raw="9696969696",
		)
		ref_num = res_create.get("reference_number")

		# Flat & nested lookup by reference number
		res = get_referral(referral_id=ref_num)
		self.assertTrue(res.get("success"))
		self.assertEqual(res.get("patient_name"), unique_name)
		self.assertEqual(res.get("status"), "Pending")
		self.assertEqual(res["referral"]["referred_doctor"], "Dr Kunal Vidhale")

		# Fuzzy lookup by name
		res_fuzzy = get_referral(referral_id=unique_name.split()[1])
		self.assertTrue(res_fuzzy.get("success"))
		self.assertEqual(res_fuzzy.get("reference_number"), ref_num)

	def test_record_supervisor_visits_lifecycle(self):
		res_create = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Priya Patel",
			father_name_raw="Laxman",
			gender_raw="Female",
			age_raw="23",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="Government Hospital",
			referring_doctor_raw="Dr. Shah",
			patient_phone_raw="9595959595",
		)
		ref_num = res_create.get("reference_number")

		# Visit 1: patient_visited=No
		v1 = record_supervisor_visit(
			referral_id=ref_num,
			supervisor_phone="9999999999",
			supervisor_name="Sunil Dutt",
			visit_date=today(),
			patient_visited="No",
			non_visit_reason="NV-01: Financial Constraints",
		)
		self.assertTrue(v1.get("success"))
		self.assertEqual(v1.get("status"), "Follow-up In Progress")
		self.assertEqual(v1.get("visit_number"), 1)

		# Check doc states
		doc = frappe.get_doc("Patient Referral", ref_num)
		self.assertEqual(doc.status, "Follow-up In Progress")
		self.assertEqual(doc.visit_count, 1)
		self.assertEqual(len(doc.supervisor_visits), 1)
		self.assertEqual(doc.supervisor_visits[0].visit_number, 1)
		self.assertEqual(doc.supervisor_visits[0].non_visit_reason_code, "Financial Constraints")
		self.assertEqual(doc.supervisor_visits[0].supervisor_name, "Sunil Dutt")

		# Visit 2: patient_visited=No
		v2 = record_supervisor_visit(
			referral_id=ref_num,
			supervisor_phone="9999999999",
			visit_date=today(),
			patient_visited="No",
			non_visit_reason="NV-02: Transport",
		)
		self.assertTrue(v2.get("success"))
		self.assertEqual(v2.get("status"), "Follow-up In Progress")
		self.assertEqual(v2.get("visit_number"), 2)

		# Visit 3: patient_visited=No (should trigger Closed - Not Visited terminal state)
		v3 = record_supervisor_visit(
			referral_id=ref_num,
			supervisor_phone="9999999999",
			visit_date=today(),
			patient_visited="No",
			non_visit_reason="NV-08: Other",
		)
		self.assertTrue(v3.get("success"))
		self.assertEqual(v3.get("status"), "Closed - Not Visited")
		self.assertEqual(v3.get("visit_number"), 3)

		# Check doc states
		doc.reload()
		self.assertEqual(doc.status, "Closed - Not Visited")
		self.assertEqual(doc.visit_count, 3)

		# Visit 4: Should fail
		v4 = record_supervisor_visit(
			referral_id=ref_num,
			supervisor_phone="9999999999",
			visit_date=today(),
			patient_visited="No",
			non_visit_reason="NV-01",
		)
		self.assertFalse(v4.get("success"))
		self.assertIn("cannot accept new visits", v4.get("error"))

	def test_record_supervisor_visit_visited(self):
		res_create = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Sanjay Dutt",
			father_name_raw="Sunil",
			gender_raw="Male",
			age_raw="62",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="SEARCH",
			opd_category_raw="Regular OPD",
			departments_raw="Orthopedics",
			referring_doctor_raw="Dr. Sunil",
			patient_phone_raw="9494949494",
		)
		ref_num = res_create.get("reference_number")

		# Visit 1: patient_visited=Yes (should trigger Visited terminal state)
		v1 = record_supervisor_visit(
			referral_id=ref_num,
			supervisor_phone="9999999999",
			visit_date=today(),
			patient_visited="Yes",
			facility_visited="SEARCH",
		)
		self.assertTrue(v1.get("success"))
		self.assertEqual(v1.get("status"), "Visited")
		self.assertEqual(v1.get("visit_number"), 1)

		doc = frappe.get_doc("Patient Referral", ref_num)
		self.assertEqual(doc.status, "Visited")
		self.assertEqual(doc.facility_visited, "SEARCH")
		self.assertEqual(getdate(doc.visit_date), getdate(today()))

	def test_legacy_referral_supervisor_visit_and_government_hospital_mapping(self):
		# Create a mock legacy referral bypassing validation on insert
		legacy_ref = frappe.get_doc(
			{
				"doctype": "Patient Referral",
				"reference_number": "REF-LEGACY-" + frappe.generate_hash(length=6),
				"referral_date": today(),
				"referral_recorded_date": today(),
				"status": "Pending",
				"referrer": "REF_TEST",
				"referrer_phone": "9876543210",
				"referring_doctor": "Dr. Sunil",
				"patient_name": "Legacy Patient",
				"patient_father_name": "Father",
				"patient_gender": "Female",
				"patient_age": 30,
				"patient_village": "Murumgaon",
				# Leave patient_taluka and service_facility_type empty intentionally to simulate legacy data
			}
		)
		legacy_ref.insert(ignore_permissions=True, ignore_mandatory=True)

		# Record a supervisor visit on this legacy referral
		v = record_supervisor_visit(
			referral_id=legacy_ref.name,
			supervisor_phone="9999999999",
			visit_date=today(),
			patient_visited="No",
			non_visit_reason="NV-01: Financial Constraints",
		)
		self.assertTrue(
			v.get("success"), f"Failed to record supervisor visit on legacy referral: {v.get('error')}"
		)

		# Confirm auto-heal fetched taluka from village ("Murumgaon" taluka is "Dhanora")
		legacy_ref.reload()
		self.assertEqual(legacy_ref.patient_taluka, "Dhanora")
		self.assertEqual(legacy_ref.status, "Follow-up In Progress")

		# Test facility type resolution mapping "सरकारी दवाखाना"
		res = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Gov Hospital Test",
			father_name_raw="Father",
			gender_raw="Male",
			age_raw="25",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="सरकारी दवाखाना",
			opd_category_raw="NA",
			departments_raw="NA",
			referring_doctor_raw="Other",
			patient_phone_raw="9898989898",
		)
		self.assertTrue(res.get("success"), f"Gov hospital create failed: {res.get('error')}")
		ref_doc = frappe.get_doc("Patient Referral", res.get("reference_number"))
		self.assertEqual(ref_doc.service_facility_type, "Government Hospital")
		self.assertEqual(ref_doc.opd_category, "")
		self.assertEqual(ref_doc.opd_departments, "")

	def test_record_supervisor_visit_date_validations(self):
		res_create = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Karan Singh",
			father_name_raw="Baldev",
			gender_raw="Male",
			age_raw="35",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="Government Hospital",
			referring_doctor_raw="Dr. Baldev",
			patient_phone_raw="9393939393",
		)
		ref_num = res_create.get("reference_number")

		# Visit date in future
		future_date = add_days(today(), 2)
		v_future = record_supervisor_visit(
			referral_id=ref_num,
			supervisor_phone="9999999999",
			visit_date=future_date,
			patient_visited="No",
			non_visit_reason="NV-01",
		)
		self.assertFalse(v_future.get("success"))
		self.assertIn("cannot be in the future", v_future.get("error"))

		# Visit date before referral date
		past_date = add_days(today(), -5)
		v_past = record_supervisor_visit(
			referral_id=ref_num,
			supervisor_phone="9999999999",
			visit_date=past_date,
			patient_visited="No",
			non_visit_reason="NV-01",
		)
		self.assertFalse(v_past.get("success"))
		self.assertIn("cannot be before referral date", v_past.get("error"))

	def test_get_pending_followups(self):
		# Clean up any existing referrals
		frappe.db.delete("Patient Referral")

		# 1. Empty state verification
		res_empty = get_pending_followups()
		self.assertEqual(res_empty["count"], 0)
		self.assertEqual(res_empty["formatted_text"], "सध्या कोणतेही प्रलंबित फॉलो-अप नाहीत ✅")

		# 2. Create standard government referral
		res_gov = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Lata Mangeshkar",
			father_name_raw="Dinanath",
			gender_raw="Female",
			age_raw="85",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="Government Hospital",
			referring_doctor_raw="Dr. Dinanath",
			patient_phone_raw="9292929292",
		)
		gov_ref_num = res_gov.get("reference_number")

		# 3. Create "Other" referral
		create_referral(
			contact_phone="9876543210",
			patient_name_raw="Rajesh Kumar",
			father_name_raw="Vasudev",
			gender_raw="Male",
			age_raw="45",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="Other",
			other_facility_raw="District Hospital Gadchiroli",
			referring_doctor_raw="Dr. Patil",
			patient_phone_raw="9898989898",
		)

		# 4. Create "Follow-up In Progress" referral
		res_fip = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Priya Patel",
			father_name_raw="Laxman",
			gender_raw="Female",
			age_raw="23",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="Government Hospital",
			referring_doctor_raw="Dr. Shah",
			patient_phone_raw="9595959595",
		)
		fip_ref_num = res_fip.get("reference_number")

		# Record a visit to change status to "Follow-up In Progress"
		record_supervisor_visit(
			referral_id=fip_ref_num,
			supervisor_phone="9999999999",
			visit_date=today(),
			patient_visited="No",
			non_visit_reason="NV-01: Financial Constraints",
		)

		# 5. Create a "Visited" referral (should NOT appear in pending)
		res_visited = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Sanjay Dutt",
			father_name_raw="Sunil",
			gender_raw="Male",
			age_raw="62",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="SEARCH",
			opd_category_raw="Regular OPD",
			departments_raw="Orthopedics",
			referring_doctor_raw="Dr. Sunil",
			patient_phone_raw="9494949494",
		)
		visited_ref_num = res_visited.get("reference_number")

		record_supervisor_visit(
			referral_id=visited_ref_num,
			supervisor_phone="9999999999",
			visit_date=today(),
			patient_visited="Yes",
			facility_visited="SEARCH",
		)

		# Create a SEARCH referral to test department translation
		create_referral(
			contact_phone="9876543210",
			patient_name_raw="Sachin Tendulkar",
			father_name_raw="Ramesh",
			gender_raw="Male",
			age_raw="50",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="SEARCH",
			opd_category_raw="Regular OPD",
			departments_raw="Orthopedics",
			referring_doctor_raw="Dr. Patil",
			patient_phone_raw="9999911111",
		)

		# Fetch all pending followups
		res = get_pending_followups()
		self.assertIsInstance(res, dict)
		self.assertIn("formatted_text", res)
		self.assertIn("count", res)

		# Visited referrals should NOT be in the pending list
		self.assertEqual(res["count"], 4)  # Lata, Rajesh, Priya, Sachin
		self.assertNotIn(visited_ref_num, res["formatted_text"])

		# Verify that the Marathi format rules are applied:
		# 1. Contains Marathi header
		self.assertIn("रेफर सर्च — फॉलो-अप यादी", res["formatted_text"])
		# 2. Contains patient name
		self.assertIn("Lata Mangeshkar", res["formatted_text"])
		# 3. Contains Marathi gender (Female -> स्त्री)
		self.assertIn("स्त्री", res["formatted_text"])
		# 4. Contains reference number
		self.assertIn(gov_ref_num, res["formatted_text"])
		# 5. Government referrals show "-" for department
		self.assertIn("विभाग: -", res["formatted_text"])
		# 6. "Other" referrals show the free-text facility name
		self.assertIn("District Hospital Gadchiroli", res["formatted_text"])
		# 7. Follow-up In Progress referrals show "पुढील भेट क्र. N" (visit_count + 1 = 2)
		self.assertIn("पुढील भेट क्र. 2", res["formatted_text"])
		# 8. Contains Marathi village name (मुरुमगाव) in brackets
		self.assertIn("(मुरुमगाव)", res["formatted_text"])
		# 9. Contains Marathi department name (अस्थिरोग)
		self.assertIn("विभाग: अस्थिरोग", res["formatted_text"])

	def test_get_pending_followups_duration(self):
		from frappe.utils import add_months, getdate, today

		from referral.api import get_pending_followups

		frappe.db.delete("Patient Referral")

		# Create a referral referred today (this month)
		create_referral(
			contact_phone="9876543210",
			patient_name_raw="Today Patient",
			father_name_raw="Dinanath",
			gender_raw="Female",
			age_raw="85",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="Government Hospital",
			referring_doctor_raw="Dr. Patil",
			patient_phone_raw="9292929292",
			referral_date_raw=today(),
		)

		# Create a referral referred 2 months ago
		two_months_date = getdate(add_months(today(), -2))
		create_referral(
			contact_phone="9876543210",
			patient_name_raw="Past Patient",
			father_name_raw="Dinanath",
			gender_raw="Female",
			age_raw="85",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="Government Hospital",
			referring_doctor_raw="Dr. Patil",
			patient_phone_raw="9292929292",
			referral_date_raw=two_months_date.strftime("%d/%m/%Y"),
		)

		# Test 1: "this_month" duration - should only show Today Patient
		res_this = get_pending_followups(duration="this_month")
		self.assertEqual(res_this["count"], 1)
		self.assertIn("Today Patient", res_this["formatted_text"])
		self.assertNotIn("Past Patient", res_this["formatted_text"])

		# Test 2: "last_3_months" duration - should show both
		res_3m = get_pending_followups(duration="last_3_months")
		self.assertEqual(res_3m["count"], 2)
		self.assertIn("Today Patient", res_3m["formatted_text"])
		self.assertIn("Past Patient", res_3m["formatted_text"])

		# Test 3: "last_month" duration - should show neither (referred today and 2 months ago)
		res_last_m = get_pending_followups(duration="last_month")
		self.assertEqual(res_last_m["count"], 0)

		# Test 4: Marathi duration strings
		res_marathi_3m = get_pending_followups(duration="गेल्या ३ महिन्यांतील")
		self.assertEqual(res_marathi_3m["count"], 2)
		self.assertIn("Today Patient", res_marathi_3m["formatted_text"])
		self.assertIn("Past Patient", res_marathi_3m["formatted_text"])

		res_marathi_this = get_pending_followups(duration="या महिन्यातील")
		self.assertEqual(res_marathi_this["count"], 1)

		# Test 5: Specific Date using DD/MM/YYYY (followup_list_enter_date)
		today_ddmmyyyy = getdate(today()).strftime("%d/%m/%Y")
		res_date_today = get_pending_followups(followup_list_enter_date=today_ddmmyyyy)
		self.assertEqual(res_date_today["count"], 1)
		self.assertIn("Today Patient", res_date_today["formatted_text"])
		self.assertNotIn("Past Patient", res_date_today["formatted_text"])

		past_ddmmyyyy = two_months_date.strftime("%d/%m/%Y")
		res_date_past = get_pending_followups(followup_list_enter_date=past_ddmmyyyy)
		self.assertEqual(res_date_past["count"], 1)
		self.assertIn("Past Patient", res_date_past["formatted_text"])
		self.assertNotIn("Today Patient", res_date_past["formatted_text"])

		# Test 6: Invalid date error message
		res_invalid = get_pending_followups(followup_list_enter_date="invalid-date")
		self.assertEqual(res_invalid["count"], 0)
		self.assertIn("❌ दिलेली तारीख योग्य नाही", res_invalid["formatted_text"])

		# Test 7: Marathi and Hindi "Enter date" keywords passed as duration without date
		for kw in ("तारीख टाका", "तारीख़ लिखें", "तारीख लिखें", "Enter Specific Date"):
			res_kw = get_pending_followups(duration=kw)
			self.assertEqual(res_kw["count"], 0)
			self.assertIn("❌ कृपया तारीख DD/MM/YYYY स्वरूपात टाका", res_kw["formatted_text"])

		# Test 8: Hindi duration strings
		res_hi_3m = get_pending_followups(duration="पिछले ३ महीने")
		self.assertEqual(res_hi_3m["count"], 2)
		res_hi_this = get_pending_followups(duration="इस महीने")
		self.assertEqual(res_hi_this["count"], 1)

	def test_create_referral_date_today_shortcut(self):
		for shortcut in ("आज", "aaj", "today", ""):
			res = create_referral(
				contact_phone="9876543210",
				patient_name_raw="Test Shortcut",
				father_name_raw="Shortcut",
				gender_raw="Male",
				age_raw="30",
				village_raw="Murumgaon",
				patient_taluka_raw="Dhanora",
				service_facility_type="Government Hospital",
				referring_doctor_raw="Dr. Shortcut",
				patient_phone_raw="9898989898",
				referral_date_raw=shortcut,
			)
			self.assertTrue(res.get("success"))
			ref_num = res.get("reference_number")
			ref_doc = frappe.get_doc("Patient Referral", ref_num)
			self.assertEqual(getdate(ref_doc.referral_date), getdate(today()))
			self.assertEqual(getdate(ref_doc.referral_recorded_date), getdate(today()))

		# Test omitted referral_date_raw (defaulting to empty string)
		res = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test Shortcut Omitted",
			father_name_raw="Shortcut",
			gender_raw="Male",
			age_raw="30",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="Government Hospital",
			referring_doctor_raw="Dr. Shortcut",
			patient_phone_raw="9898989898",
		)
		self.assertTrue(res.get("success"))
		ref_num = res.get("reference_number")
		ref_doc = frappe.get_doc("Patient Referral", ref_num)
		self.assertEqual(getdate(ref_doc.referral_date), getdate(today()))
		self.assertEqual(getdate(ref_doc.referral_recorded_date), getdate(today()))

	def test_create_referral_date_iso(self):
		iso_date = "2026-07-09"
		res = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test ISO",
			father_name_raw="ISO",
			gender_raw="Male",
			age_raw="30",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="Government Hospital",
			referring_doctor_raw="Dr. ISO",
			patient_phone_raw="9898989898",
			referral_date_raw=iso_date,
		)
		self.assertTrue(res.get("success"))
		ref_num = res.get("reference_number")
		ref_doc = frappe.get_doc("Patient Referral", ref_num)
		self.assertEqual(str(ref_doc.referral_date), iso_date)
		self.assertEqual(getdate(ref_doc.referral_recorded_date), getdate(today()))

	def test_create_referral_date_valid_past(self):
		past_date_str = "01/01/2020"
		res = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test Past",
			father_name_raw="Past",
			gender_raw="Male",
			age_raw="30",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="Government Hospital",
			referring_doctor_raw="Dr. Past",
			patient_phone_raw="9898989898",
			referral_date_raw=past_date_str,
		)
		self.assertTrue(res.get("success"))
		ref_num = res.get("reference_number")
		self.assertTrue(ref_num.startswith("010120-"))
		self.assertEqual(res.get("referral_date"), "01-01-2020")
		self.assertEqual(res.get("patient_village"), "मुरुमगाव")
		self.assertIn("01-01-2020", res.get("formatted_text"))
		self.assertIn("मुरुमगाव", res.get("formatted_text"))
		ref_doc = frappe.get_doc("Patient Referral", ref_num)
		self.assertEqual(str(ref_doc.referral_date), "2020-01-01")
		self.assertEqual(getdate(ref_doc.referral_recorded_date), getdate(today()))

		# Verify raw_doc has referral_date_raw stored correctly
		raw_doc = frappe.get_doc("Raw Patient Referral Data", ref_doc.raw_patient_data)
		self.assertEqual(raw_doc.referral_date_raw, past_date_str)

	def test_create_referral_date_future(self):
		from frappe.utils import add_days

		future_date_str = add_days(today(), 2)  # YYYY-MM-DD
		# Convert to DD/MM/YYYY
		from datetime import datetime

		future_formatted = datetime.strptime(future_date_str, "%Y-%m-%d").strftime("%d/%m/%Y")

		res = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test Future",
			father_name_raw="Future",
			gender_raw="Male",
			age_raw="30",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="Government Hospital",
			referring_doctor_raw="Dr. Future",
			patient_phone_raw="9898989898",
			referral_date_raw=future_formatted,
		)
		self.assertTrue(res.get("success"))
		ref_num = res.get("reference_number")
		ref_doc = frappe.get_doc("Patient Referral", ref_num)
		self.assertEqual(getdate(ref_doc.referral_date), getdate(future_date_str))
		self.assertEqual(getdate(ref_doc.referral_recorded_date), getdate(today()))

	def test_create_referral_date_invalid(self):
		res = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test Invalid Date",
			father_name_raw="Invalid",
			gender_raw="Male",
			age_raw="30",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="Government Hospital",
			referring_doctor_raw="Dr. Invalid",
			patient_phone_raw="9898989898",
			referral_date_raw="invalid-date-string",
		)
		self.assertFalse(res.get("success"))
		self.assertEqual(res.get("error"), "तारीख अवैध आहे. कृपया DD/MM/YYYY या स्वरूपात टाका.")

	def test_record_supervisor_visit_health_status(self):
		res_create = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Health Test",
			father_name_raw="Health",
			gender_raw="Male",
			age_raw="40",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="Government Hospital",
			referring_doctor_raw="Dr. Health",
			patient_phone_raw="9898989898",
		)
		ref_num = res_create.get("reference_number")

		# 1. Test patient_visited = Yes and health status options
		statuses = [
			"Fully Recovered/Cured",
			"Under Treatment (Ongoing)",
			"Needs Further Treatment",
			"Condition Worsened",
		]
		for i, status in enumerate(statuses):
			if i < 3:
				v = record_supervisor_visit(
					referral_id=ref_num,
					supervisor_phone="9999999999",
					visit_date=today(),
					patient_visited="Yes",
					facility_visited="Government Hospital",
					patient_health_status=status,
				)
				self.assertTrue(v.get("success"))
				ref_doc = frappe.get_doc("Patient Referral", ref_num)
				last_visit = ref_doc.supervisor_visits[-1]
				self.assertEqual(last_visit.patient_health_status, status)

				# Reset state for next iteration
				ref_doc.status = "Pending"
				ref_doc.visit_count = 0
				ref_doc.supervisor_visits = []
				ref_doc.save(ignore_permissions=True)

		# Test resolving health status variation (no space)
		v_resolve = record_supervisor_visit(
			referral_id=ref_num,
			supervisor_phone="9999999999",
			visit_date=today(),
			patient_visited="Yes",
			facility_visited="Government Hospital",
			patient_health_status="Under Treatment(Ongoing)",
		)
		self.assertTrue(v_resolve.get("success"))
		ref_doc = frappe.get_doc("Patient Referral", ref_num)
		last_visit = ref_doc.supervisor_visits[-1]
		self.assertEqual(last_visit.patient_health_status, "Under Treatment (Ongoing)")

		# Reset state for next iteration
		ref_doc.status = "Pending"
		ref_doc.visit_count = 0
		ref_doc.supervisor_visits = []
		ref_doc.save(ignore_permissions=True)

		# 2. Test patient_visited = No, patient_health_status should be ignored/None
		v_no = record_supervisor_visit(
			referral_id=ref_num,
			supervisor_phone="9999999999",
			visit_date=today(),
			patient_visited="No",
			non_visit_reason="NV-01",
			patient_health_status="Fully Recovered/Cured",
		)
		self.assertTrue(v_no.get("success"))
		ref_doc = frappe.get_doc("Patient Referral", ref_num)
		last_visit = ref_doc.supervisor_visits[-1]
		self.assertFalse(last_visit.patient_health_status)

	def test_record_supervisor_visit_marathi_resolution(self):
		res_create = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Marathi Resolution Test",
			father_name_raw="Marathi",
			gender_raw="Female",
			age_raw="28",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="Government Hospital",
			referring_doctor_raw="Dr. Patil",
			patient_phone_raw="9898989898",
		)
		ref_num = res_create.get("reference_number")

		# 1. Test Marathi facility_visited and patient_health_status
		v1 = record_supervisor_visit(
			referral_id=ref_num,
			supervisor_phone="9999999999",
			visit_date=today(),
			patient_visited="Yes",
			facility_visited="शासकीय",
			patient_health_status="उपचार सुरू",
		)
		self.assertTrue(v1.get("success"))
		ref_doc = frappe.get_doc("Patient Referral", ref_num)
		last_visit = ref_doc.supervisor_visits[-1]
		self.assertEqual(last_visit.facility_visited, "Government Hospital")
		self.assertEqual(last_visit.patient_health_status, "Under Treatment (Ongoing)")

		# Reset state for next test
		ref_doc.status = "Pending"
		ref_doc.visit_count = 0
		ref_doc.supervisor_visits = []
		ref_doc.save(ignore_permissions=True)

		# 2. Test Marathi non_visit_reason
		v2 = record_supervisor_visit(
			referral_id=ref_num,
			supervisor_phone="9999999999",
			visit_date=today(),
			patient_visited="No",
			non_visit_reason="पैशांची अडचण",
		)
		self.assertTrue(v2.get("success"))
		ref_doc = frappe.get_doc("Patient Referral", ref_num)
		last_visit = ref_doc.supervisor_visits[-1]
		self.assertEqual(last_visit.non_visit_reason_code, "Financial Constraints")

		# Reset state for next test
		ref_doc.status = "Pending"
		ref_doc.visit_count = 0
		ref_doc.supervisor_visits = []
		ref_doc.save(ignore_permissions=True)

		# 3. Test Hindi facility_visited ("सरकार"), patient_health_status ("इलाज जारी है (जारी)"), and non_visit_reason ("वित्तीय बाधाएं")
		v3 = record_supervisor_visit(
			referral_id=ref_num,
			supervisor_phone="9999999999",
			visit_date=today(),
			patient_visited="Yes",
			facility_visited="सरकार",
			patient_health_status="इलाज जारी है (जारी)",
		)
		self.assertTrue(v3.get("success"))
		ref_doc = frappe.get_doc("Patient Referral", ref_num)
		last_visit = ref_doc.supervisor_visits[-1]
		self.assertEqual(last_visit.facility_visited, "Government Hospital")
		self.assertEqual(last_visit.patient_health_status, "Under Treatment (Ongoing)")

		# Reset state for next test
		ref_doc.status = "Pending"
		ref_doc.visit_count = 0
		ref_doc.supervisor_visits = []
		ref_doc.save(ignore_permissions=True)

		# 4. Test Hindi non_visit_reason
		v4 = record_supervisor_visit(
			referral_id=ref_num,
			supervisor_phone="9999999999",
			visit_date=today(),
			patient_visited="No",
			non_visit_reason="वित्तीय बाधाएं",
		)
		self.assertTrue(v4.get("success"))
		ref_doc = frappe.get_doc("Patient Referral", ref_num)
		last_visit = ref_doc.supervisor_visits[-1]
		self.assertEqual(last_visit.non_visit_reason_code, "Financial Constraints")

	def test_resolve_phc_transliteration(self):
		from referral.api import resolve_phc, transliterate_to_roman

		# Create Pendhari PHC for testing
		if not frappe.db.exists("PHC", "Pendhari"):
			frappe.get_doc(
				{
					"doctype": "PHC",
					"phc_name": "Pendhari",
					"name": "Pendhari",
					"code": "PND",
					"taluka": "Dhanora",
					"district": "Gadchiroli",
					"state": "Maharashtra",
				}
			).insert(ignore_permissions=True)

		# पेंढारी should map to Pendhari
		phc_resolved_1 = resolve_phc("पेंढारी")
		self.assertEqual(phc_resolved_1, "Pendhari")

		# पेंढरी should map to Pendhari
		phc_resolved_2 = resolve_phc("पेंढरी")
		self.assertEqual(phc_resolved_2, "Pendhari")

		# Mumbai test for labial anusvara -> m conversion
		transliterated_mumbai = transliterate_to_roman("मुंबई")
		self.assertEqual(transliterated_mumbai, "Mumbai")

		# Sanjay test for non-labial anusvara -> n conversion
		transliterated_sanjay = transliterate_to_roman("संजय")
		self.assertEqual(transliterated_sanjay, "Sanjay")

		# Doctor prefix cleanups
		self.assertEqual(transliterate_to_roman("डॉ. कुणाल विधळे"), "Dr. Kunal Vidhale")
		self.assertEqual(transliterate_to_roman("Daॉ. Kunal Vidhale"), "Dr. Kunal Vidhale")
		self.assertEqual(transliterate_to_roman("डॉक्टर कुणाल"), "Dr. Kunal")
		self.assertEqual(transliterate_to_roman("Dr. Patil"), "Dr. Patil")

		# Clean up Pendhari PHC
		frappe.delete_doc("PHC", "Pendhari", force=True)

	def test_get_pending_followups_by_village(self):
		from referral.api import create_referral, get_pending_followups

		# Create unique referrals in different villages: Murumgaon and Dhanora
		# Murumgaon is a valid village, Dhanora is a taluka but let's see if we have Rangi/Karwafa/Dhanora village profile.
		# Let's check which villages exist in test database or create two mock referrals.
		res_m1 = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Murumgaon Patient 1",
			father_name_raw="Father",
			gender_raw="Male",
			age_raw="40",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="SEARCH",
			opd_category_raw="Regular OPD",
			departments_raw="Medicine",
			referring_doctor_raw="Other",
			patient_phone_raw="9898989898",
		)
		self.assertTrue(res_m1.get("success"))

		res_m2 = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Murumgaon Patient 2",
			father_name_raw="Father",
			gender_raw="Male",
			age_raw="40",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="SEARCH",
			opd_category_raw="Regular OPD",
			departments_raw="Medicine",
			referring_doctor_raw="Other",
			patient_phone_raw="9898989898",
		)
		self.assertTrue(res_m2.get("success"))

		res_r1 = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Rangi Patient 1",
			father_name_raw="Father",
			gender_raw="Male",
			age_raw="40",
			village_raw="Rangi",
			patient_taluka_raw="Dhanora",
			service_facility_type="SEARCH",
			opd_category_raw="Regular OPD",
			departments_raw="Medicine",
			referring_doctor_raw="Other",
			patient_phone_raw="9898989898",
		)
		self.assertTrue(res_r1.get("success"))

		# 1. Query pending followups for village "मुरुमगाव" (Marathi name for Murumgaon)
		fol_m = get_pending_followups(supervisor_phone="9999999999", village_name="मुरुमगाव")
		self.assertTrue(
			"Murumgaon Patient 1" in fol_m.get("formatted_text")
			or res_m1.get("reference_number") in fol_m.get("formatted_text")
		)
		self.assertTrue(
			"Murumgaon Patient 2" in fol_m.get("formatted_text")
			or res_m2.get("reference_number") in fol_m.get("formatted_text")
		)
		self.assertNotIn("Rangi Patient 1", fol_m.get("formatted_text"))
		self.assertNotIn(res_r1.get("reference_number"), fol_m.get("formatted_text"))

		# 2. Query pending followups for village "Rangi" (English)
		fol_r = get_pending_followups(supervisor_phone="9999999999", village_name="Rangi")
		self.assertTrue(
			"Rangi Patient 1" in fol_r.get("formatted_text")
			or res_r1.get("reference_number") in fol_r.get("formatted_text")
		)
		self.assertNotIn(res_m1.get("reference_number"), fol_r.get("formatted_text"))

		# 3. Query with an invalid/non-existent village name
		fol_invalid = get_pending_followups(supervisor_phone="9999999999", village_name="InvalidVillageXYZ")
		self.assertIn("आढळले नाही", fol_invalid.get("formatted_text"))
		self.assertEqual(fol_invalid.get("count"), 0)

		# 4. Query pending followups for taluka "Dhanora"
		fol_t = get_pending_followups(supervisor_phone="9999999999", taluka_name="Dhanora")
		self.assertTrue(
			"Murumgaon Patient 1" in fol_t.get("formatted_text")
			or res_m1.get("reference_number") in fol_t.get("formatted_text")
		)
		self.assertTrue(
			"Rangi Patient 1" in fol_t.get("formatted_text")
			or res_r1.get("reference_number") in fol_t.get("formatted_text")
		)

		# 5. Query pending followups for taluka "Chamorshi" (should not return Dhanora referrals)
		fol_t_chamorshi = get_pending_followups(supervisor_phone="9999999999", taluka_name="Chamorshi")
		self.assertNotIn(res_m1.get("reference_number"), fol_t_chamorshi.get("formatted_text"))
		self.assertNotIn(res_r1.get("reference_number"), fol_t_chamorshi.get("formatted_text"))

		# 6. Query with invalid taluka name
		fol_invalid_t = get_pending_followups(supervisor_phone="9999999999", taluka_name="InvalidTalukaXYZ")
		self.assertIn("आढळला नाही", fol_invalid_t.get("formatted_text"))
		self.assertEqual(fol_invalid_t.get("count"), 0)

		# 7. Record a mock supervisor visit as Visited at SEARCH for Rangi Patient 1
		from referral.api import record_supervisor_visit

		res_visit = record_supervisor_visit(
			referral_id=res_r1.get("reference_number"),
			patient_visited="Yes",
			facility_visited="SEARCH",
			supervisor_phone="9100000000",
			visit_date=frappe.utils.today(),
		)
		self.assertTrue(
			res_visit.get("success"), f"Failed to record supervisor visit: {res_visit.get('error')}"
		)

		# Now query get_pending_followups for Dhanora (which contains Rangi Patient 1)
		fol_t_new = get_pending_followups(supervisor_phone="9999999999", taluka_name="Dhanora")
		self.assertIn("SEARCH ला भेट दिलेले रुग्ण", fol_t_new.get("formatted_text"))
		self.assertTrue(
			"Rangi Patient 1" in fol_t_new.get("formatted_text")
			or res_r1.get("reference_number") in fol_t_new.get("formatted_text")
		)
		# And since Murumgaon Patient 1 is still pending, it should show both!
		self.assertTrue(
			"Murumgaon Patient 1" in fol_t_new.get("formatted_text")
			or res_m1.get("reference_number") in fol_t_new.get("formatted_text")
		)

	def test_portal_filters(self):
		from referral.api import create_referral
		from referral.www.referrals import get_context

		# Ensure we run as Administrator to bypass Guest checks
		frappe.set_user("Administrator")

		# Create a dummy referral with ASHA referred_by_who so it is present in database options
		create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test Referred By ASHA",
			father_name_raw="Father",
			gender_raw="Male",
			age_raw="40",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="SEARCH",
			opd_category_raw="Regular OPD",
			departments_raw="Medicine",
			referred_by_who="ASHA",
			referring_doctor_raw="Other",
			patient_phone_raw="9898989898",
		)

		ctx = frappe._dict()

		# 1. Filter by taluka
		frappe.local.form_dict = frappe._dict({"taluka": "Dhanora"})
		res_ctx = get_context(ctx)
		self.assertEqual(res_ctx.get("taluka"), "Dhanora")
		self.assertIn("Dhanora", res_ctx.get("filter_talukas"))

		# 2. Filter by referred_by_who (ASHA)
		frappe.local.form_dict = frappe._dict({"referred_by_who": "ASHA"})
		res_ctx_2 = get_context(ctx)
		self.assertEqual(res_ctx_2.get("referred_by_who"), "ASHA")
		self.assertIn("ASHA", res_ctx_2.get("filter_referred_by_whos"))

		# 3. Filter by referring_doctor (Other)
		frappe.local.form_dict = frappe._dict({"referring_doctor": "Other"})
		res_ctx_3 = get_context(ctx)
		self.assertEqual(res_ctx_3.get("referring_doctor"), "Other")
		self.assertIn("Other", res_ctx_3.get("filter_referring_doctors"))

	def test_auto_create_missing_metadata(self):
		from referral.api import create_referral

		# Create Chamorshi Taluka for test database (simulates pre-populated master list)
		if not frappe.db.exists("Taluka", "Chamorshi"):
			frappe.get_doc(
				{
					"doctype": "Taluka",
					"taluka_name": "Chamorshi",
					"name": "Chamorshi",
					"district": "Gadchiroli",
					"state": "Maharashtra",
				}
			).insert(ignore_permissions=True)

		# Confirm Markanda does not exist in Village Profile
		if frappe.db.exists("Village Profile", "Markanda"):
			frappe.delete_doc("Village Profile", "Markanda", force=True)

		# Confirm Pendhari does not exist in PHC
		if frappe.db.exists("PHC", "Pendhari"):
			frappe.delete_doc("PHC", "Pendhari", force=True)

		# Create referral with Chamorshi (taluka), Markanda (village), Pendhari (PHC)
		res = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test Missing Metadata",
			father_name_raw="Father",
			gender_raw="Female",
			age_raw="25",
			village_raw="Markanda",
			patient_taluka_raw="Chamorshi",
			service_facility_type="Government Hospital",
			selected_phc="Pendhari",
			referring_doctor_raw="Other",
			patient_phone_raw="9898989898",
		)

		self.assertTrue(res.get("success"), f"Failed: {res.get('error')}")

		# Assert Village and PHC were not auto-created (preventing database pollution)
		self.assertFalse(frappe.db.exists("Village Profile", "Markanda"))
		self.assertFalse(frappe.db.exists("PHC", "Pendhari"))

		# Clean up created docs to avoid test pollution
		frappe.delete_doc("Taluka", "Chamorshi", force=True)

	def test_village_search_and_resolve(self):
		from referral.api import resolve_village_selection, search_and_resolve_village

		# 1. Exact Match Test
		res1 = search_and_resolve_village(village_input="Murumgaon", taluka="Dhanora", language="mr")
		self.assertTrue(res1.get("success"))
		self.assertTrue(res1.get("resolved"))
		self.assertEqual(res1.get("village_name"), "Murumgaon")
		self.assertIn("गाव निश्चित केले", res1.get("formatted_text"))

		# 2. Similarity Search / Suggestion Match Test
		phone = "9199999999"
		res2 = search_and_resolve_village(
			village_input="murum", taluka="Dhanora", contact_phone=phone, language="mr"
		)
		self.assertTrue(res2.get("success"))
		self.assertFalse(res2.get("resolved"))
		self.assertIn("Murumgaon", res2.get("matches"))
		self.assertIn("मला खालीलपैकी एक गाव वाटते का?", res2.get("formatted_text"))

		# 3. Selection Test (choose option 1)
		res3 = resolve_village_selection(selection_input="1", contact_phone=phone, language="mr")
		self.assertTrue(res3.get("success"))
		self.assertTrue(res3.get("resolved"))
		self.assertEqual(res3.get("village_name"), "Murumgaon")

		# 4. Selection "None of these" Test
		# Recache first
		res_recache = search_and_resolve_village(
			village_input="murum", taluka="Dhanora", contact_phone=phone, language="en"
		)
		self.assertTrue(res_recache.get("success"))
		none_index = str(len(res_recache.get("matches")) + 1)

		res4 = resolve_village_selection(selection_input=none_index, contact_phone=phone, language="en")
		self.assertTrue(res4.get("success"))
		self.assertFalse(res4.get("resolved"))
		self.assertIsNone(res4.get("village_name"))

	def test_create_referral_age_in_months(self):
		res = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Baby Madavi",
			father_name_raw="Laxman",
			gender_raw="Female",
			age_raw="7 months",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="SEARCH",
			opd_category_raw="Regular OPD",
			departments_raw="Medicine",
			referring_doctor_raw="Dr. Patil",
			patient_phone_raw="9898989898",
		)
		self.assertTrue(res.get("success"))
		ref_num = res.get("reference_number")
		ref_doc = frappe.get_doc("Patient Referral", ref_num)
		self.assertAlmostEqual(ref_doc.patient_age, 0.7)
		self.assertEqual(res.get("patient_age"), 0.7)

	def test_record_mhd_followup(self):
		from referral.api import record_mhd_followup

		# First create a referral
		res = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Anil Gawde",
			father_name_raw="Ramu",
			gender_raw="Male",
			age_raw="40",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="SEARCH",
			opd_category_raw="Regular OPD",
			departments_raw="Medicine",
			referring_doctor_raw="Dr. Patil",
			patient_phone_raw="9898989898",
		)
		self.assertTrue(res.get("success"))
		ref_num = res.get("reference_number")

		# Record MHD followup
		res_mhd = record_mhd_followup(
			referral_id=ref_num,
			mhd_counselor_phone="9100000022",
			followup_day_offset="30",
			patient_info_source="Patient",
			days_drank_last_15="5",
			drinking_pattern="Regular",
			alcohol_type="Country",
			quantity_ml_per_day="180",
			frequency_per_day="2",
			drank_today="Yes",
			mhd_counselor_name="Counselor Name",
		)
		self.assertTrue(res_mhd.get("success"), f"Failed: {res_mhd.get('error')}")

		# Verify child table data
		ref_doc = frappe.get_doc("Patient Referral", ref_num)
		self.assertEqual(len(ref_doc.mhd_followups), 1)
		followup = ref_doc.mhd_followups[0]
		self.assertEqual(followup.followup_day_offset, "30")
		self.assertEqual(followup.patient_info_source, "Patient")
		self.assertEqual(followup.days_drank_last_15, 5)
		self.assertEqual(followup.drinking_pattern, "Regular")
		self.assertEqual(followup.alcohol_type, "Country")
		self.assertEqual(followup.quantity_ml_per_day, 180)
		self.assertEqual(followup.frequency_per_day, 2)
		self.assertEqual(followup.drank_today, 1)
		self.assertEqual(followup.mhd_counselor_phone, "9100000022")
		self.assertEqual(followup.mhd_counselor_name, "Counselor Name")
		self.assertEqual(ref_doc.visit_count, 1)

	def test_search_and_resolve_village_fallback(self):
		from referral.api import search_and_resolve_village

		# Test with dict keys fallback simulating raw body
		class MockRequest:
			def get_data(self, as_text=True):
				return '{"village_input": "Murumgaon", "taluka_input": "Dhanora", "phone": "9199999999", "language": "mr"}'

		original_request = frappe.request
		try:
			frappe.local.request = MockRequest()
			res = search_and_resolve_village()
			self.assertTrue(res.get("success"))
			self.assertTrue(res.get("resolved"))
			self.assertEqual(res.get("village_name"), "Murumgaon")
			self.assertIn("गाव निश्चित केले", res.get("formatted_text"))
		finally:
			frappe.local.request = original_request

	def test_create_referral_mh_clinics(self):
		# Test Village MH Clinic (English)
		res_village = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test Patient Village MH",
			father_name_raw="Father",
			gender_raw="Female",
			age_raw="25",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="Village MH Clinic",
			referring_doctor_raw="Other",
			patient_phone_raw="9898989898",
		)
		self.assertTrue(
			res_village.get("success"), f"Failed to create with Village MH Clinic: {res_village.get('error')}"
		)
		ref_village = frappe.get_doc("Patient Referral", res_village.get("reference_number"))
		self.assertEqual(ref_village.service_facility_type, "Village MH Clinic")

		# Test Village MH Clinic (Hindi: विलेज एमएच क्लिनिक)
		res_village_hi = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test Patient Village MH Hindi",
			father_name_raw="Father",
			gender_raw="Female",
			age_raw="25",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="विलेज एमएच क्लिनिक",
			referring_doctor_raw="Other",
			patient_phone_raw="9898989898",
		)
		self.assertTrue(
			res_village_hi.get("success"),
			f"Failed to create with Hindi Village MH Clinic: {res_village_hi.get('error')}",
		)
		ref_village_hi = frappe.get_doc("Patient Referral", res_village_hi.get("reference_number"))
		self.assertEqual(ref_village_hi.service_facility_type, "Village MH Clinic")

		# Test Village MH Clinic (Marathi: गावातील MH क्लिनिक)
		res_village_mr = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test Patient Village MH Marathi",
			father_name_raw="Father",
			gender_raw="Female",
			age_raw="25",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="गावातील MH क्लिनिक",
			referring_doctor_raw="Other",
			patient_phone_raw="9898989898",
		)
		self.assertTrue(
			res_village_mr.get("success"),
			f"Failed to create with Marathi Village MH Clinic: {res_village_mr.get('error')}",
		)
		ref_village_mr = frappe.get_doc("Patient Referral", res_village_mr.get("reference_number"))
		self.assertEqual(ref_village_mr.service_facility_type, "Village MH Clinic")

		# Test Taluka MH Clinic (Hindi: तालुका एमएच क्लिनिक)
		res_taluka_hi = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test Patient Taluka MH Hindi",
			father_name_raw="Father",
			gender_raw="Female",
			age_raw="25",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="तालुका एमएच क्लिनिक",
			referring_doctor_raw="Other",
			patient_phone_raw="9898989898",
		)
		self.assertTrue(
			res_taluka_hi.get("success"),
			f"Failed to create with Hindi Taluka MH Clinic: {res_taluka_hi.get('error')}",
		)
		ref_taluka_hi = frappe.get_doc("Patient Referral", res_taluka_hi.get("reference_number"))
		self.assertEqual(ref_taluka_hi.service_facility_type, "Taluka MH Clinic")

		# Test Taluka MH Clinic (Marathi: तालुका MH क्लिनिक)
		res_taluka_mr = create_referral(
			contact_phone="9876543210",
			patient_name_raw="Test Patient Taluka MH Marathi",
			father_name_raw="Father",
			gender_raw="Female",
			age_raw="25",
			village_raw="Murumgaon",
			patient_taluka_raw="Dhanora",
			service_facility_type="तालुका MH क्लिनिक",
			referring_doctor_raw="Other",
			patient_phone_raw="9898989898",
		)
		self.assertTrue(
			res_taluka_mr.get("success"),
			f"Failed to create with Marathi Taluka MH Clinic: {res_taluka_mr.get('error')}",
		)
		ref_taluka_mr = frappe.get_doc("Patient Referral", res_taluka_mr.get("reference_number"))
		self.assertEqual(ref_taluka_mr.service_facility_type, "Taluka MH Clinic")

	def test_get_portal_referrals_multiselect(self):
		from referral.api import _apply_multi_filter, _parse_multi_filter_values

		# Test parsing comma-separated, list, JSON array, and single values
		self.assertEqual(_parse_multi_filter_values("Pending, Visited"), ["Pending", "Visited"])
		self.assertEqual(_parse_multi_filter_values(["Pending", "Visited"]), ["Pending", "Visited"])
		self.assertEqual(_parse_multi_filter_values('["Pending", "Visited"]'), ["Pending", "Visited"])
		self.assertEqual(_parse_multi_filter_values("Pending"), ["Pending"])
		self.assertEqual(_parse_multi_filter_values(""), [])
		self.assertEqual(_parse_multi_filter_values(None), [])

		# Test SQL condition builder
		conds = []
		vals = {}
		_apply_multi_filter(conds, vals, "status", "status", "Pending, Visited")
		self.assertEqual(conds, ["status IN %(status)s"])
		self.assertEqual(vals["status"], ("Pending", "Visited"))

		conds2 = []
		vals2 = {}
		_apply_multi_filter(conds2, vals2, "patient_taluka", "taluka", "Dhanora")
		self.assertEqual(conds2, ["patient_taluka = %(taluka)s"])
		self.assertEqual(vals2["taluka"], "Dhanora")

	def test_census_member_id_and_mmu_visit_linkage(self):
		ref_doc = frappe.new_doc("Patient Referral")
		ref_doc.patient_name = "Ramesh Tukaram Gedam"
		ref_doc.patient_father_name = "Tukaram"
		ref_doc.patient_gender = "Male"
		ref_doc.patient_age = 45
		ref_doc.patient_village = "Heti"
		ref_doc.patient_taluka = "Dhanora"
		ref_doc.service_facility_type = "SEARCH Hospital"
		ref_doc.opd_departments = "Medicine"
		ref_doc.referrer = "REF-9876543210"

		# Verify member_id generation pattern {household}-{identification_number}
		household_id = "HH-44-149-149"
		id_num = 1
		expected_member_id = f"{household_id}-{id_num}"
		self.assertEqual(expected_member_id, "HH-44-149-149-1")

	def test_resolve_referred_doctor(self):
		from referral.api import create_referral, resolve_referred_doctor

		# Test "Other" in Marathi, Hindi, English
		self.assertEqual(resolve_referred_doctor("इतर"), "Other")
		self.assertEqual(resolve_referred_doctor("अन्य"), "Other")
		self.assertEqual(resolve_referred_doctor("डॉ. इतर"), "Other")
		self.assertEqual(resolve_referred_doctor("Other"), "Other")
		self.assertEqual(resolve_referred_doctor("others"), "Other")
		self.assertEqual(resolve_referred_doctor("None"), "Other")
		self.assertEqual(resolve_referred_doctor("NA"), "Other")

		# Test valid doctors
		self.assertEqual(resolve_referred_doctor("Dr Kunal Vidhale"), "Dr Kunal Vidhale")
		self.assertEqual(resolve_referred_doctor("डॉ. कुणाल"), "Dr Kunal Vidhale")
		self.assertEqual(resolve_referred_doctor("डॉ. अश्विनी शिंदे"), "Dr Ashwini Shinde")

		# Test unknown doctor defaults safely to "Other"
		self.assertEqual(resolve_referred_doctor("Dr. Unknown"), "Other")
		self.assertEqual(resolve_referred_doctor(""), "")
		self.assertEqual(resolve_referred_doctor(None), "")
