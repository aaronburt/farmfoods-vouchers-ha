"""Shared examples for the Farmfoods Vouchers tests."""

VALID_URL = (
    "https://www.farmfoods.co.uk/Vouchers?"
    "campaign_id=123&id=456&email_address=user@example.com"
)
SENSOR = "sensor.farmfoods_user_example_com_vouchers"
HTML_WITH_VOUCHERS = """
<div id="active_vouchers">
  <div class="well">
    <h3>AB-12-CD-34</h3>
    <h4 style="color:red">£5 off</h4>
    <h4>Valid From: 01/01/2026</h4>
    <h4>Expires: 31/01/2026</h4>
  </div>
  <div class="well">
    <h3>EF-56-GH-78</h3>
    <h4 style="color:red">£2.50 off</h4>
    <h4>Valid From: 05/01/2026</h4>
    <h4>Expires: 15/01/2026</h4>
  </div>
</div>
"""
