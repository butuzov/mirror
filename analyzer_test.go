package mirror

import (
	"testing"

	"golang.org/x/tools/go/analysis/analysistest"
)

func TestAll(t *testing.T) {
	analysistest.Run(t, analysistest.TestData(), NewAnalyzer())
}

func TestSuggestedFixes(t *testing.T) {
	analysistest.RunWithSuggestedFixes(t, analysistest.TestData(), NewAnalyzer(), "fixes")
}

func TestTestFileFiltering(t *testing.T) {
	t.Run("skipped by default", func(t *testing.T) {
		analysistest.Run(t, analysistest.TestData(), NewAnalyzer(), "skiptests")
	})
	t.Run("included when enabled", func(t *testing.T) {
		analyzer := NewAnalyzer()
		if err := analyzer.Flags.Set("with-tests", "true"); err != nil {
			t.Fatal(err)
		}
		analysistest.Run(t, analysistest.TestData(), analyzer, "includetests")
	})
}
