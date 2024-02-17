document.addEventListener('DOMContentLoaded', function() {
  frappe.call({
    method: "mobilytics.gmao_settings.utils.is_not_administrator",
    callback: function(r) {
      if (r.message) {
        // Load the CSS file dynamically if the user is not Administrator
        $('<link>', {
           rel: 'stylesheet',
           type: 'text/css',
           href: '/assets/mobilytics/css/desk_mobilytics.css'
        }).appendTo('head');
      }
    }
  });
});