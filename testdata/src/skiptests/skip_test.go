package skiptests

import "unicode/utf8"

func check(s string) bool { return utf8.Valid([]byte(s)) }
