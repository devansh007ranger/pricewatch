from pricewatch.scraper import parse_price_text


def test_parse_price_text_found():
    html = '<div><span class="price">₹1,299</span></div>'
    assert parse_price_text(html, "span.price") == "₹1,299"


def test_parse_price_text_missing():
    assert parse_price_text("<div></div>", "span.price") is None
