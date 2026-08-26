import hashlib

from custom_components.farmfoods_vouchers.parser import parse_vouchers


SAMPLE_HTML = """
<div id="active_vouchers">
  <div class="well">
    <h3>AB-12-CD-34</h3>
    <h4 style="color:red; font-weight:bold;">£5 off £50</h4>
    <h4>Valid From: 01/01/2026</h4>
    <h4>Expires: 31/01/2026</h4>
  </div>
  <div class="well">
    <h3>EF-56-GH-78</h3>
    <h4 style="color:red">10% off</h4>
    <h4>Valid From: 05/01/2026</h4>
    <h4>Expires: 15/01/2026</h4>
  </div>
</div>
<div id="expired_vouchers">
  <div class="well">
    <h3>OLD-99</h3>
    <h4 style="color:red">£2 off</h4>
    <h4>Valid From: 01/12/2025</h4>
    <h4>Expires: 31/12/2025</h4>
  </div>
</div>
"""


def test_parse_vouchers_extracts_active_vouchers():
    vouchers = parse_vouchers(SAMPLE_HTML)
    assert len(vouchers) == 2

    first = vouchers[0]
    expected_id = hashlib.sha256(b"AB-12-CD-34").hexdigest()[:16]
    assert first["id"] == expected_id
    assert first["code"] == "AB-12-CD-34"
    assert first["discount"] == "£5 off £50"
    assert first["valid_from"] == "01/01/2026"
    assert first["expires"] == "31/01/2026"

    second = vouchers[1]
    assert second["code"] == "EF-56-GH-78"
    assert second["discount"] == "10% off"
    assert second["valid_from"] == "05/01/2026"
    assert second["expires"] == "15/01/2026"


def test_parse_vouchers_empty_when_no_active_section():
    assert parse_vouchers("<div><p>No vouchers</p></div>") == []


def test_parse_vouchers_ignores_wells_without_h3():
    html = """
    <div id="active_vouchers">
      <div class="well">
        <h4>Valid From: 01/01/2026</h4>
      </div>
    </div>
    """
    assert parse_vouchers(html) == []
