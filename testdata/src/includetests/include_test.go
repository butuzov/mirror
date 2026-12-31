package includetests

import "unicode/utf8"

func check(s string) bool { return utf8.Valid([]byte(s)) } // want `avoid allocations with utf8.ValidString`
