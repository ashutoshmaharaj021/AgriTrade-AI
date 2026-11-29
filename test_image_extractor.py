from backend.image_extractor import extract_quote


image_path = "C:\\Users\\Ashutosh Maharaj\\Pictures\\Screenshots\\Screenshot 2026-11-28 171347.png"

try:

    result = extract_quote(image_path)

    print("\n========== EXTRACTED QUOTATION ==========")

    print(result)

except Exception as error:

    print("\nImage extraction failed:")
    print(error)