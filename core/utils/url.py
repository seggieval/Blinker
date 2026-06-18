import re

def normalize_fb_url(url: str) -> str:
    """
    Convert messy FB Marketplace URLs like:
    https://facebook.com/marketplace/item/12345/?ref=search&tracking=...
    
    Into:
    https://www.facebook.com/marketplace/item/12345
    """
    if not url:
        return url

    # extract /marketplace/item/<id>
    match = re.search(r"(\/marketplace\/item\/\d+)", url)
    if not match:
        return url

    path = match.group(1)
    return "https://www.facebook.com" + path
