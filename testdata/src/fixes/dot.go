package fixes

import . "unicode/utf8"

func dot(s string) bool {
	return Valid([]byte(s)) // want `avoid allocations with utf8.ValidString`
}
