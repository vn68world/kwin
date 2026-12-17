"""Remove ChatGPT attribution parameters from links generated from articles."""
from urllib.parse import unquote_plus, urlsplit, urlunsplit


def clean_url(url):
    if not url:
        return url
    parts = urlsplit(url)
    params = parts.query.split('&')
    kept = []
    for param in params:
        key, _, value = param.partition('=')
        if unquote_plus(key).lower() == 'utm_source' and unquote_plus(value).lower() == 'chatgpt.com':
            continue
        kept.append(param)
    if len(kept) == len(params):
        return url
    return urlunsplit((parts.scheme, parts.netloc, parts.path, '&'.join(kept), parts.fragment))
