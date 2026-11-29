from backend.image_extractor import extract_quote
from backend.quote_parser import parse_quote_response


def process_quotation(image_path):

    raw_response = extract_quote(image_path)

    validated_quote = parse_quote_response(raw_response)

    return validated_quote