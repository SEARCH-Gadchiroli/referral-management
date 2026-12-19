// Copyright (c) 2026, SEARCH and contributors
// For license information, please see license.txt

// wrapped so its helpers stay out of the global scope
(() => {
	const CENSUS_EXPORT_API = "referral.census_export";

	frappe.listview_settings["Census Household"] = {
		onload(listview) {
			if (!frappe.model.can_export("Census Household")) return;

			listview.page.add_menu_item(__("Export All (Background)"), () => start_export(listview));

			// the export job tells this user's open pages when it has finished
			frappe.realtime.off("census_household_export_done");
			frappe.realtime.on("census_household_export_done", () => {
				if (listview.page) listview.page.clear_indicator();
			});

			show_export_status(listview);
		},

		refresh(listview) {
			if (!frappe.model.can_export("Census Household")) return;
			show_export_status(listview);
		},
	};

	function show_export_status(listview) {
		frappe
			.call({ method: `${CENSUS_EXPORT_API}.get_census_household_export_status`, freeze: false })
			.then((r) => set_export_indicator(listview, r.message));
	}

	function set_export_indicator(listview, status) {
		if (status && status.pending) {
			listview.page.set_indicator(
				status.status === "started" ? __("Export in progress…") : __("Export queued…"),
				"orange"
			);
		} else {
			listview.page.clear_indicator();
		}
	}

	function pending_message(status) {
		const when = status.since ? frappe.datetime.str_to_user(status.since) : "";
		const what =
			status.status === "started"
				? __("An export is already in progress (started {0}).", [when])
				: __("An export is already queued (since {0}).", [when]);
		return `${what} ${__("You will be notified when it is ready.")}`;
	}

	function start_export(listview) {
		frappe
			.call({ method: `${CENSUS_EXPORT_API}.get_census_household_export_status` })
			.then((r) => {
				const status = r.message;
				if (status && status.pending) {
					set_export_indicator(listview, status);
					frappe.msgprint({ title: __("Export"), message: pending_message(status), indicator: "orange" });
					return;
				}

				frappe.confirm(
					__(
						"Export every Census Household matching the current filters, with all child tables? You will get a notification with the download link when it is ready."
					),
					() =>
						frappe
							.call({
								method: `${CENSUS_EXPORT_API}.start_census_household_export`,
								args: { filters: listview.get_filters_for_args() },
							})
							.then((res) => {
								const result = res.message || {};
								if (!result.queued) {
									// another tab or click got there first
									set_export_indicator(listview, result);
									frappe.msgprint({
										title: __("Export"),
										message: pending_message(result),
										indicator: "orange",
									});
									return;
								}
								set_export_indicator(listview, { pending: true, status: "queued" });
								frappe.show_alert({
									message: __("Export started. You will be notified when it is ready."),
									indicator: "blue",
								});
							})
				);
			});
	}
})();
