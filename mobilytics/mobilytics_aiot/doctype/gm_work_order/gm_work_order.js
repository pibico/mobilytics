frappe.ui.form.on('GM Work Order', {
  refresh: function(frm) {
    set_asset_query(frm);
    set_inspection_log_query(frm);
    setup_fill_assets_button(frm);
    setup_address_query(frm);
  },
  maintenance_type: function(frm) {
    generate_work_order_number(frm);
  },
  responsible: function(frm) {
    if (frm.doc.responsible) {
      frm.set_value('work_status', 'Assigned');
      frm.refresh_field('work_status');
    }
  },
  project: function(frm) {
    setup_address_query(frm);
  }
});
//
function set_asset_query(frm) {
  frm.fields_dict['assets_to_review'].grid.get_field('asset').get_query = function() {
    return {
      filters: {
        'project': frm.doc.project
      }
    };
  };
}
//
function set_inspection_log_query(frm) {
  frm.fields_dict['assets_to_review'].grid.get_field('inspection_log').get_query = function(doc, cdt, cdn) {
    var child = locals[cdt][cdn];
    var filters = {
      'project': frm.doc.project
    };
    if (child.asset) {
      filters['asset'] = child.asset;
    }
    return { filters: filters };
  };
}
//
function setup_fill_assets_button(frm) {
  frm.add_custom_button(__('Fill Assets'), function() {
    if (!frm.doc.project) {
      frappe.msgprint(__('Please select a project first.'));
      return;
    }
    frappe.db.get_list('GM Asset', {
      fields: ['name', 'asset_name', 'location'],
      filters: {
        'project': frm.doc.project
      },
      limit: 3000
    }).then(assets => {
      if (assets.length > 0) {
        frm.clear_table('assets_to_review');
        assets.forEach(asset => {
          const child = frm.add_child('assets_to_review');
          child.asset = asset.name;
          child.asset_name = asset.asset_name;
          child.location = asset.location;
        });
        frm.refresh_field('assets_to_review');
      } else {
        frappe.msgprint(__('No assets found for this project.'));
      }
    });
  });
}
//
function setup_address_query(frm) {
  if (frm.doc.project) {
    frappe.call({
      method: 'mobilytics.gmao_settings.utils.get_addresses_from_project',
      args: {
        project: frm.doc.project
      },
      callback: function(r) {
        if (r.message && r.message.length > 0) {
          frm.set_query('address', function() {
            return {
              filters: [
                ['name', 'in', r.message]
              ]
            };
          });
        } else {
          frm.set_query('address', function() {
            return {
              filters: {
                name: ''
              }
            };
          });
        }
      }
    });
  } else {
    frm.set_query('address', function() {
      return {
        filters: {
          name: ''
        }
      };
    });
  }
}
//
function generate_work_order_number(frm) {
  let abbreviation = frm.doc.abbreviation;
  frappe.db.get_list('GM Work Order', {
    fields: ['work_order_number'],
    filters: {
      'work_order_number': ['like', abbreviation + '%']
    },
    order_by: 'name desc'
  }).then(records => {
    let nextNumber = 1;
    if (records.length > 0) {
      let numbers = records.map(record => {
        return parseInt(record.work_order_number.replace(abbreviation, '')) || 0;
      });
      nextNumber = Math.max(...numbers) + 1;
    }
    let formattedNumber = nextNumber.toString().padStart(9, '0');
    frm.set_value('work_order_number', abbreviation + formattedNumber);
  });
}