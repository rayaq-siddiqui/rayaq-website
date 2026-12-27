import gzip

MIN_BYTES = 500
_COMPRESSIBLE_TYPES = {
    "application/javascript",
    "application/json",
    "application/xml",
    "application/atom+xml",
    "image/svg+xml",
    "text/css",
    "text/html",
    "text/javascript",
    "text/plain",
}


def compress(data):
    return gzip.compress(data, compresslevel=6, mtime=0)


def decompress(data):
    return gzip.decompress(data)


def accepts_gzip(request):
    return request.accept_encodings.quality("gzip") > 0


def compress_response(request, response):
    if response.mimetype not in _COMPRESSIBLE_TYPES:
        return response
    response.vary.add("Accept-Encoding")
    if response.status_code == 206 or response.status_code < 200 or response.status_code in (204, 304):
        return response
    if "Content-Encoding" in response.headers or not accepts_gzip(request):
        return response

    response.direct_passthrough = False
    data = response.get_data()
    if len(data) < MIN_BYTES:
        return response
    response.set_data(compress(data))
    response.headers["Content-Encoding"] = "gzip"
    response.headers.pop("Accept-Ranges", None)
    etag, _ = response.get_etag()
    if etag:
        response.set_etag(etag, weak=True)
    return response
