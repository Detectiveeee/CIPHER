"""Explainable, offline heuristics for reviewing pasted text and URLs."""

import re
from urllib.parse import urlsplit


_URL_PATTERN = re.compile(r"(?i)\b(?:https?://|www\.)[^\s<>'\"]+")
_SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly",
}
_BRANDS = ("paypal", "microsoft", "google", "apple", "amazon", "bankofamerica")
_RISK_WORDS = (
    "verify your account", "password expires", "urgent action", "suspended",
    "confirm your identity", "wire transfer", "gift card", "act immediately",
)


def _hostname(value: str) -> str:
    candidate = value.strip().rstrip(".,);!?]")
    if candidate.lower().startswith("www."):
        candidate = "http://" + candidate
    elif "://" not in candidate:
        candidate = "http://" + candidate
    try:
        return (urlsplit(candidate).hostname or "").lower().rstrip(".")
    except ValueError:
        return ""


def analyze_text(text: str) -> dict:
    """Score common warning signs without resolving or visiting any links."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Enter a URL or message to review.")
    if len(text) > 10000:
        raise ValueError("Input is too long. Limit the review to 10,000 characters.")

    findings = []
    points = 0

    def add_finding(label: str, explanation: str, weight: int) -> None:
        nonlocal points
        findings.append({"finding": label, "explanation": explanation, "points": weight})
        points += weight

    urls = _URL_PATTERN.findall(text)
    normalized_urls = [url.rstrip(".,);!?]") for url in urls]
    if not urls and re.search(r"\b[\w.-]+\.[a-z]{2,}\b", text, re.IGNORECASE):
        normalized_urls = [match.group(0) for match in re.finditer(r"\b[\w.-]+\.[a-z]{2,}\b", text, re.I)]
    if not normalized_urls:
        add_finding("No link detected", "No URL was found; review the message context manually.", 0)

    for raw_url in normalized_urls:
        candidate = raw_url if "://" in raw_url else "http://" + raw_url
        try:
            parsed = urlsplit(candidate)
            host = (parsed.hostname or "").lower()
        except ValueError:
            parsed, host = None, ""
        if not host:
            add_finding("Unusual URL structure", "A link could not be parsed as a normal hostname.", 25)
            continue
        if "@" in parsed.netloc:
            add_finding("Misleading URL credentials", "An @ symbol can make text before it look like the destination.", 25)
        if re.fullmatch(r"\d{1,3}(?:\.\d{1,3}){3}", host):
            add_finding("IP-address destination", "The link uses a numeric address instead of a recognizable domain.", 20)
        if host.startswith("xn--") or ".xn--" in host:
            add_finding("Encoded domain name", "Punycode can make look-alike domain names harder to recognize.", 20)
        labels = host.split(".")
        subdomains = labels[:-2]
        if len(subdomains) >= 3:
            add_finding("Many subdomains", "The hostname has several nested subdomains; check the registered domain carefully.", 12)
        if host in _SHORTENERS:
            add_finding("Link shortener", "The short link hides its final destination until opened.", 15)
        for brand in _BRANDS:
            if brand in host and not (
                host == brand + ".com"
                or host.endswith("." + brand + ".com")
                or (brand == "paypal" and host.endswith(".paypal.com"))
                or (brand == "google" and host.endswith(".google.com"))
            ):
                add_finding("Possible brand impersonation", "The hostname mentions {} but is not its usual .com domain.".format(brand), 25)
                break
        if parsed and parsed.scheme.lower() == "http":
            add_finding("Unencrypted link", "The link uses HTTP, which does not encrypt the connection.", 8)
        if parsed and len(parsed.path.split("/")) > 7:
            add_finding("Unusually complex link", "The URL contains many path segments; inspect it carefully.", 8)

    lower_text = text.lower()
    matches = [phrase for phrase in _RISK_WORDS if phrase in lower_text]
    if matches:
        add_finding(
            "Pressure or sensitive-action wording",
            "The text uses urgency or account/payment language: {}.".format(", ".join(matches[:4])),
            min(25, 10 + 3 * (len(matches) - 1)),
        )
    if len(urls) >= 4:
        add_finding("Multiple links", "Several links in one message increase the chance of a deceptive destination.", 10)
    if re.search(r"%[0-9a-f]{2}", text, re.IGNORECASE):
        add_finding("Encoded URL characters", "Percent-encoded characters can obscure parts of a URL.", 8)

    score = min(points, 100)
    if score >= 60:
        level = "High"
    elif score >= 30:
        level = "Moderate"
    else:
        level = "Lower"
    recommendations = [
        "Do not enter passwords, payment details, or one-time codes from a link in an unexpected message.",
        "Verify requests through a known, independently obtained contact method.",
    ]
    if score >= 30:
        recommendations.insert(0, "Avoid opening the link; inspect the registered domain with your organization’s approved process.")
    return {
        "score": score,
        "risk_level": level,
        "findings": findings,
        "recommendations": recommendations,
        "links_found": len(normalized_urls),
        "notice": "Heuristic review only. No link was visited; this is not definitive detection.",
    }
