class_name Fmt
extends RefCounted
## Number formatting for on-screen text: big numbers get thousands separators (12500 -> "12,500").


## A whole number with commas every three digits, e.g. -1234567 -> "-1,234,567".
static func num(value: int) -> String:
	var digits: String = str(absi(value))
	var out: String = ""
	while digits.length() > 3:
		out = "," + digits.substr(digits.length() - 3) + out
		digits = digits.substr(0, digits.length() - 3)
	return ("-" if value < 0 else "") + digits + out
