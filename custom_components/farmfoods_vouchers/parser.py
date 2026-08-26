import hashlib
from html.parser import HTMLParser


class VoucherParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._in_active = False
        self._in_well = False
        self._well_depth = 0
        self._tag: str | None = None
        self._attrs: dict[str, str] = {}
        self._text: list[str] = []
        self._current: dict[str, str] = {}
        self.vouchers: list[dict] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k: (v or "") for k, v in attrs}
        if attr_map.get("id") == "active_vouchers":
            self._in_active = True
        elif attr_map.get("id") == "expired_vouchers":
            self._in_active = False

        if not self._in_active:
            return

        if "well" in attr_map.get("class", "").split():
            self._in_well = True
            self._well_depth = 1
            self._current = {"discount": "", "valid_from": "", "expires": ""}
        elif self._in_well and tag == "div":
            self._well_depth += 1

        if self._in_well and tag in ("h3", "h4"):
            self._tag = tag
            self._attrs = attr_map
            self._text = []

    def handle_data(self, data: str) -> None:
        if self._tag:
            self._text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if not self._in_active or not self._in_well:
            return

        if tag == self._tag:
            text = "".join(self._text).strip()
            if tag == "h3":
                self._current["code"] = text
            elif tag == "h4":
                style = self._attrs.get("style", "")
                if "color:red" in style:
                    self._current["discount"] = text
                elif text.startswith("Valid From:"):
                    self._current["valid_from"] = text.removeprefix("Valid From:").strip()
                elif text.startswith("Expires:"):
                    self._current["expires"] = text.removeprefix("Expires:").strip()
            self._tag = None

        if tag == "div" and self._in_well:
            self._well_depth -= 1
            if self._well_depth == 0:
                if "code" in self._current:
                    code = self._current["code"]
                    voucher_id = hashlib.sha256(code.encode()).hexdigest()[:16]
                    self.vouchers.append({
                        "id": voucher_id,
                        "code": code,
                        "discount": self._current["discount"],
                        "valid_from": self._current["valid_from"],
                        "expires": self._current["expires"],
                    })
                self._in_well = False
                self._current = {}


def parse_vouchers(html: str) -> list[dict]:
    parser = VoucherParser()
    parser.feed(html)
    return parser.vouchers
