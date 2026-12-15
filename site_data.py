"""Everything about this site that differs between the channels. build_index.py (the shared kit) reads it."""

C = {
    "name": "Schematic Alive",
    "domain": "https://schematicalive.com",
    "channel": "https://www.youtube.com/@SchematicAlive",
    "tagline": "How things work, drawn to life.",
    "one": "machine", "anchor": "machines",            # what a page is: "machine" / "machines" (#machines on the home page)
    "logo": "logo-gear.png", "wordmark": "logo-sketch.png",
    "hero": "car",                                      # the exploded car from hero_svg.py
    "hero_note": "Pick any part of the car to open its page: build it, press Run, watch the video.",
    "search_hint": "Search: engine, watch, light…",
    "list_name": "How things work: interactive machines",
    "home_title": "How Things Work, Animated: Build Real Machines and Run Them | Schematic Alive",
    "home_desc": "How does a car engine, a fridge or a rocket really work? Take a machine apart, build it back part by part, press Run and watch it come alive.",
    "og_title": "Schematic Alive: how things work, drawn to life",
    "og_desc": "Take a machine apart, build it back, press Run and watch how it works, with narrated animated videos.",
}

# Filter groups, in the order the chips show. Add a new group here and tag pages with it.
CATEGORIES = [("cars", "Cars"), ("household", "Household"), ("gadgets", "Gadgets"), ("other", "Other")]
CATEGORY = {
    **{s: "cars" for s in ("car-intro", "starting", "engine", "valves", "fuel-injection", "ignition", "turbo",
                           "exhaust", "cooling", "oil", "clutch", "gearbox", "differential", "brakes", "steering",
                           "suspension", "car-together", "tesla-wall", "tesla-fly", "tesla-launch")},
    **{s: "household" for s in ("key-and-lock", "edison-bulb", "led-bulb", "air-fryer", "air-cooler",
                                "air-conditioner", "washing-machine", "fridge", "vacuum-cleaner", "lighter",
                                "coffee-roasting", "coffee-grinder", "espresso-shot", "steam-wand")},
    **{s: "gadgets" for s in ("magsafe-charging", "wifi-router", "wireless-earphones", "headphone-dac",
                              "microphone-adc", "smart-glasses", "foldable-screen", "solid-state-battery",
                              "hearing-aid", "automatic-watch")},
    **{s: "other" for s in ("steam-locomotive", "rocket-engine")},
}

# YouTube publish time (GMT+6, the channel's Studio time), read from Studio on 2026-12-15.
# Same-day uploads keep Studio's order through the minutes.
RELEASES = {
    "JO3mDQUjP7U": "2026-12-28T23:00",
    "XNH3dTPAqxg": "2026-11-25T12:00", "LcvqI1PM55Y": "2026-11-25T12:01", "52zkXxgZg5w": "2026-11-25T12:02",
    "lshbeR0ziwM": "2026-11-25T12:03", "P5QlsvrbyXA": "2026-11-25T12:04", "BVDiNkK-3Sg": "2026-11-25T12:05",
    "wvN5kBEjQw8": "2026-11-25T12:06", "bb9Uu0xazXI": "2026-11-25T12:07", "gQGakfsYLQ0": "2026-11-26T12:00",
    "k892FEHaDZ8": "2026-11-26T12:01", "bP0dY9foWzA": "2026-11-27T12:00", "uxI_NFOhIMc": "2026-11-28T23:00",
    "esHnp5aKzXU": "2026-11-29T23:30", "JcnbfPOwlZU": "2026-11-30T23:00", "q1_48Z5odYU": "2026-12-01T23:00",
    "HTJF7CXIzjg": "2026-12-02T23:00", "OlFFngyiPTQ": "2026-12-03T23:00", "H_QLf-KiFqI": "2026-12-04T23:00",
    "FVouknnaCeE": "2026-12-05T23:00", "oqTDSPbD0T0": "2026-12-06T23:00", "FFMrf92JDzg": "2026-12-07T23:00",
    "6oDV2I1EdjM": "2026-12-08T23:00", "GRMYF4vjGfk": "2026-12-09T23:00", "IYnsCoaR_yY": "2026-12-10T23:00",
    "7bW9lySFfNQ": "2026-12-11T23:00", "5szYLl_M6BU": "2026-12-12T23:00", "ouHLuXWisx8": "2026-12-14T00:00",
    "ynLOBmp9ovw": "2026-12-14T23:00", "xfU2CkWV8j0": "2026-12-15T23:00", "RuxpD23HR1I": "2026-12-16T23:00",
    "MBSIssxQm-g": "2026-12-17T23:00", "kMfKCzsYfHQ": "2026-12-18T23:00", "3dJTq0A_Qpo": "2026-12-19T23:00",
    "HIrrNAzf0Cs": "2026-12-20T23:00", "BAjrADk4FZg": "2026-12-21T23:00", "dtzlHWxQyWI": "2026-12-22T23:00",
    "VEYA_lGR-OU": "2026-12-23T23:00", "VYDLCWLdvbY": "2026-12-24T23:00", "DTzMLEpZgF8": "2026-12-25T23:00",
    "Zc_oEjiVLF8": "2026-12-26T23:00", "gJmNobIluU8": "2026-12-27T23:00",
    "Uc4Nbr8YFjE": "2026-12-29T23:00", "UiiHi4G1iGg": "2026-12-30T23:00", "12YXA8T01Fs": "2026-12-31T23:00",
    "jK1PZgDQrBw": "2027-01-01T23:00",
}
