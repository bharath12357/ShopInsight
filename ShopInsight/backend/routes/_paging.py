from flask import request
def page_args(default=10):
    try: page = max(1, int(request.args.get("page", 1))); size = max(1, min(int(request.args.get("page_size", default)), 200))
    except ValueError: page, size = 1, default
    return page, size
def envelope(items, total, page, size):
    return {"items": items, "total": total, "page": page, "page_size": size, "pages": max(1, -(-total // size))}
