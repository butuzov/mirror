package fixes

import (
	"bytes"
	r "regexp"
	"unicode/utf8"
)

func check(s string, b []byte, re *r.Regexp) {
	_ = utf8.Valid([]byte(s)) // want `avoid allocations with utf8.ValidString`
	_ = re.Match([]byte(s)) // want `avoid allocations with \(\*regexp.Regexp\).MatchString`
	_ = bytes.Contains([]byte(s), []byte(s)) // want `avoid allocations with strings.Contains`
	_ = bytes.Contains([]byte(s), b) // only one argument is converted
	_ = utf8.Valid(b)
}
