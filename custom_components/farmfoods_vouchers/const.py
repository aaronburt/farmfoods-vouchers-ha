DOMAIN = "farmfoods_vouchers"
CONF_VOUCHER_URL = "voucher_url"
CONF_AUTHORIZE_REQUEST = "authorize_request"

VOUCHER_DOMAINS = {"farmfoods.co.uk", "www.farmfoods.co.uk"}
REQUIRED_URL_PARAMS = {"campaign_id", "id", "email_address"}
REQUEST_TIMEOUT_SECONDS = 15
MIN_UPDATE_INTERVAL_SECONDS = 12 * 60 * 60
MAX_UPDATE_INTERVAL_SECONDS = 16 * 60 * 60
