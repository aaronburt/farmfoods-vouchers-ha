<p align="center">
  <img src="custom_components/farmfoods_vouchers/brand/icon.png" alt="Farmfoods Vouchers" width="128" height="128">
</p>

# Farmfoods Vouchers — Home Assistant Integration

> **Disclaimer:** This is an unofficial, community-maintained project and is not affiliated with, endorsed by, or associated with Farmfoods Ltd in any way. Use at your own risk. The Farmfoods name and trademarks are the property of their respective owners.

Scrapes your personal Farmfoods voucher page and exposes a combined sensor entity of all active vouchers, with companion services to mark individual vouchers as used.

## Features

- Exposes a single sensor containing the list of active vouchers and their details
- The sensor state displays the count of active, unused vouchers
- Sensor carries attributes: `vouchers` (a list of all active vouchers), `total_vouchers`, and `unused_vouchers`
- Each voucher in the list includes: `id`, `code`, `discount`, `valid_from`, `expires`, `used`
- Companion services: `farmfoods_vouchers.mark_used` and `farmfoods_vouchers.mark_unused` to track voucher usage
- Exposes a dedicated calendar entity displaying voucher validity periods as all-day events (prefixed with `[Used]` once marked as used)
- The `used` flag status is restored and persists across Home Assistant restarts
- Vouchers are automatically removed when they are no longer active/scraped on the Farmfoods website
- Includes custom voucher logo and icon support for the Home Assistant dashboard
- Refreshes at a randomized interval between 12 and 16 hours

## Requirements

- Home Assistant 2026.1.0 or newer
- [HACS](https://hacs.xyz/) installed

## Installation

1. In HACS, go to **Integrations** → three-dot menu → **Custom repositories**
2. Add this repository URL with category **Integration**
3. Find **Farmfoods Vouchers** in HACS and install it
4. Restart Home Assistant

## Configuration

1. Go to **Settings → Devices & Services → Add Integration**
2. Search for **Farmfoods Vouchers**
3. Paste the full voucher URL from your Farmfoods email, e.g.:
   ```
   https://www.farmfoods.co.uk/Vouchers?campaign_id=...&id=...&email_address=...
   ```
4. Confirm the authorization checkbox verifying that you are the legitimate account holder authorizing access and local data processing under UK law (Computer Misuse Act 1990 & UK GDPR)
5. Click **Submit** — the integration validates the URL live before saving

## Entities

Two entities are created per configured email address:

| Entity | Type | Example State / Behavior |
|--------|------|--------------------------|
| `sensor.farmfoods_email_address_com_vouchers` | Sensor | `3` (count of unused vouchers) |
| `calendar.farmfoods_email_address_com_vouchers` | Calendar | Displays voucher validity ranges as all-day events |

### Sensor attributes

| Attribute | Description | Example |
|-----------|-------------|---------|
| `vouchers` | List of active vouchers | `[{"id": "...", "code": "...", "discount": "...", "valid_from": "...", "expires": "...", "used": false}]` |
| `total_vouchers` | Total number of active vouchers | `3` |
| `unused_vouchers` | Count of active, unused vouchers | `3` |

## Services

### Service `farmfoods_vouchers.mark_used`
Marks a specific Farmfoods voucher as used.

Parameters:
- `code` (Optional): The voucher code (e.g., `IJ-YP-GB-41`).
- `id` (Optional): The unique ID of the voucher.
*(Note: At least one of `code` or `id` must be provided.)*

### Service `farmfoods_vouchers.mark_unused`
Marks a previously used Farmfoods voucher as unused.

Parameters:
- `code` (Optional): The voucher code (e.g., `IJ-YP-GB-41`).
- `id` (Optional): The unique ID of the voucher.
*(Note: At least one of `code` or `id` must be provided.)*

## Example automation

You can use templates to loop through the vouchers. For example, to notify when a new voucher is available:

```yaml
automation:
  - alias: Notify all active Farmfoods vouchers
    trigger:
      - platform: state
        entity_id: sensor.farmfoods_aaron_gmail_com_vouchers
    action:
      - service: notify.mobile_app
        data:
          title: "Farmfoods Vouchers Update 🛒"
          message: >
            Here are your active vouchers:
            {% for voucher in state_attr('sensor.farmfoods_aaron_gmail_com_vouchers', 'vouchers') or [] %}
              - {{ voucher.discount }} (Code: {{ voucher.code }}, Expires: {{ voucher.expires }}, Used: {{ voucher.used }})
            {% endfor %}
```

## Legal Disclaimer

This project is an unofficial, community-maintained integration and is **not affiliated with, endorsed by, or associated with Farmfoods Ltd** in any way. 

By using this software, you agree to the following:
*   **Computer Misuse Act 1990 Compliance:** The voucher URL contains personal authentication tokens and endpoint parameters (`campaign_id`, `id`, `email_address`). All requests made by this integration must be lawfully authorized by the legitimate account holder under the Computer Misuse Act 1990. By configuring this integration, you certify that you are the rightful recipient of the voucher URL and explicitly authorize this software to access your personal token endpoint on your behalf. Unauthorized access to endpoints or data belonging to others is strictly prohibited.
*   **UK Data Protection Compliance (UK GDPR & DPA 2018):** This integration operates exclusively as a local tool within your Home Assistant installation. The maintainers do not collect, store, transmit, or process any personal data, and are neither a Data Controller nor a Data Processor under the UK GDPR. You retain sole custody and control of all personal data (including email addresses and voucher credentials) and are responsible for ensuring that your processing complies with the Data Protection Act 2018 and UK GDPR.
*   **Use at your own risk:** This software is provided "as is", without warranty of any kind. The maintainers assume no liability for any issues, account bans, or consequences resulting from its use.
*   **Web Scraping:** This integration automates the retrieval of your personal voucher data from the Farmfoods website. You are solely responsible for ensuring that your use of this integration complies with the Farmfoods website Terms of Service.
*   **Trademarks:** The "Farmfoods" name and related trademarks are the property of Farmfoods Ltd or their respective owners. They are used here strictly for descriptive and identification purposes.
*   **AI Assistance:** Parts of this project's code and documentation were generated with the assistance of AI to boost productivity. While reviewed for quality, please keep this in mind when using or contributing to the project.
