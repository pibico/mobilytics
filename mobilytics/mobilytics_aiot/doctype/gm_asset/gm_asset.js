// Copyright (c) 2024, pibiCo and contributors
// For license information, please see license.txt

frappe.ui.form.on('GM Asset', {
	refresh: function(frm) {
    if(!frm.doc.__islocal && frm.doc.address) {
      frappe.db.get_doc("Address", frm.doc.address).then(address => {
        // Fallback for undefined fields with empty string
        const address_line1 = address.address_line1 || '';
        const postal_code = address.postal_code || '';
        const city = address.city || '';
        const state = address.state || '';
        const country = address.country || '';

        const address_html = `
          <div class="container">
            <p><b>${address_line1}</b></p>
            <p>${postal_code}-${city} <b>(${state})</b> <big>${country}</big></p>
          </div>
        `;

        // Set the formatted address HTML to the address_html field on the form
        frm.set_df_property('address_html', 'options', address_html);
        frm.refresh_field('address_html');
        
        frm.save();
      }).catch(err => {
        console.error("Error fetching address:", err);
      });
    }
  }
});