package lint

import (
	"reflect"
	"testing"
)

func TestParseEARSPatterns(t *testing.T) {
	cases := []struct {
		in   string
		want EARS
	}{
		{
			"The Web App shall use TLS 1.3.",
			EARS{Pattern: PatUbiquitous, System: "Web App", Response: "use TLS 1.3"},
		},
		{
			"While the Upload is processing, the Web App shall show a spinner.",
			EARS{Pattern: PatState, States: []string{"the Upload is processing"}, System: "Web App", Response: "show a spinner"},
		},
		{
			"When a User submits an Upload, the Web App shall store it.",
			EARS{Pattern: PatEvent, Trigger: "a User submits an Upload", System: "Web App", Response: "store it"},
		},
		{
			"If the token has expired, then the API shall return 401.",
			EARS{Pattern: PatUnwanted, Condition: "the token has expired", HasThen: true, System: "API", Response: "return 401"},
		},
		{
			"Where Offline Mode is enabled, the Web App shall queue Uploads.",
			EARS{Pattern: PatOptional, Feature: "Offline Mode is enabled", System: "Web App", Response: "queue Uploads"},
		},
		{
			"Where Offline Mode is enabled, while the network is down, when a User submits an Upload, the Web App shall queue the Upload.",
			EARS{
				Pattern: PatComplex, Feature: "Offline Mode is enabled", States: []string{"the network is down"},
				Trigger: "a User submits an Upload", System: "Web App", Response: "queue the Upload",
			},
		},
		{
			// commas inside a clause stay in that clause
			"When the User uploads a PNG, JPEG, or GIF, the Web App shall create a thumbnail.",
			EARS{Pattern: PatEvent, Trigger: "the User uploads a PNG, JPEG, or GIF", System: "Web App", Response: "create a thumbnail"},
		},
		{
			"The API shall not log passwords.",
			EARS{Pattern: PatUbiquitous, System: "API", Response: "log passwords", Negative: true},
		},
	}
	for _, c := range cases {
		got, err := ParseEARS(c.in)
		if err != nil {
			t.Errorf("%q: unexpected error %s: %s", c.in, err.Rule, err.Message)
			continue
		}
		got.Clauses = nil
		c.want.ShallN = 1
		if !reflect.DeepEqual(*got, c.want) {
			t.Errorf("%q:\n got  %+v\n want %+v", c.in, *got, c.want)
		}
	}
}

func TestParseEARSErrors(t *testing.T) {
	cases := []struct{ in, rule string }{
		{"When the User clicks Save the Web App shall save.", "EARS-01"}, // missing comma
		{"When the User clicks Save, the Web App saves.", "EARS-01"},     // no shall
		{"The Web App shall", "EARS-01"},                                 // nothing after shall
		{"Fast and reliable, the Web App shall save.", "EARS-01"},        // non-keyword preamble
		{"When a User clicks Save, while online, the Web App shall save.", "EARS-02"},
		{"When a User clicks Save, if storage is down, then the Web App shall retry.", "EARS-05"},
		{"If storage is down, the Web App shall retry.", "EARS-04"},
		{"When a User clicks Save, then the Web App shall save.", "EARS-04"},
	}
	for _, c := range cases {
		_, err := ParseEARS(c.in)
		if err == nil {
			t.Errorf("%q: expected %s, got no error", c.in, c.rule)
			continue
		}
		if err.Rule != c.rule {
			t.Errorf("%q: expected %s, got %s (%s)", c.in, c.rule, err.Rule, err.Message)
		}
	}
}

func TestFreeFormIsNotEARS(t *testing.T) {
	for _, in := range []string{
		"Upload latency: p95 is at most 30 s.",
		"The snake must support movement in four directions.",
	} {
		e, err := ParseEARS(in)
		if e != nil || err != nil {
			t.Errorf("%q: expected free-form (nil, nil), got %+v, %+v", in, e, err)
		}
	}
}
