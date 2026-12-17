"""Search text for every page, used by build_index.py.

DESC: the Google / social description for each page (max ~155 characters). Open with the video's hook,
a puzzle or surprising fact, then promise what the visitor can do. Facts must match the video.
LONG / FULL: long videos and the chapter Shorts that belong to them. Every page listed in FULL gets
a "Full video" link (beside the Short, in the step-by-step text and in its structured data).
"""

DESC = {
    "air-conditioner": "How does an AC push heat outside on a hot day? Build the loop part by part, press Run and watch the refrigerant carry the heat away.",
    "air-cooler": "How can plain water cool a room? Build an air cooler part by part, press Run and watch the water and the air do the trick.",
    "air-fryer": "How does an air fryer make fries crispy without a pot of oil? Build one, press Run and follow the hot air, step by step.",
    "automatic-watch": "This watch has no battery. So what keeps it running? Build the movement part by part and watch your wrist wind the spring.",
    "brakes": "Your car weighs over a tonne. So how can one foot stop it? Build a disc brake, press Run and watch the fluid clamp the pads.",
    "car-intro": "A car has about 30,000 parts, but a few clever ideas make it go. Build the drivetrain and follow the power from engine to road.",
    "car-together": "Six systems, one car. What happens when you put them all together? Build it, press Run and watch the whole car drive away.",
    "clutch": "The engine never stops spinning, even at a red light. So how does the car stand still? Build a clutch and see the trick.",
    "cooling": "An engine makes enough heat to melt itself. So why doesn't it? Build the cooling system and watch the coolant carry heat away.",
    "differential": "In a turn, the outer wheel must spin faster than the inner one. Build a differential and watch its clever gears share the power.",
    "edison-bulb": "No flame. Just a thin wire. Yet it glows. How can a piece of wire make light? Build an Edison bulb, flip the switch and see.",
    "engine": "Every time you press the pedal, tiny explosions happen inside the engine. Build a cylinder, press Run and watch all four strokes.",
    "exhaust": "Burnt gas leaves the engine hot, loud and dirty. So how does it come out quiet and cleaner? Build the exhaust and follow the gas.",
    "foldable-screen": "Glass cracks when you bend it. Yet this screen folds in half! Build the layers of a foldable screen and see how it bends.",
    "fridge": "A fridge doesn't make cold. It carries heat out of the box. Build one part by part, press Run and follow the heat outside.",
    "fuel-injection": "How does an engine get exactly the right amount of fuel? Build fuel injection part by part and watch the computer time each spray.",
    "gearbox": "Why does a car need gears at all? Build a gearbox, press Run and watch first gear and top gear trade strength for speed.",
    "headphone-dac": "How do ones and zeros become music? Build a headphone DAC and follow the sound from bits to moving air, step by step.",
    "hearing-aid": "It's smaller than your thumb, yet it helps millions of people hear. Build a hearing aid and watch sound get louder inside.",
    "ignition": "Fuel needs a spark, but a car battery has only 12 volts. So where does the spark come from? Build the ignition coil and see.",
    "key-and-lock": "No guard, no password, just a few tiny pins. So how does a lock know it's your key? Build a pin tumbler lock and turn the key.",
    "led-bulb": "This bulb has no hot wire. So where does the light come from? Build an LED bulb part by part, flip the switch and watch.",
    "lighter": "A metal catches fire. A liquid turns into gas. One flick of your thumb does both. Build a lighter and see how it makes fire.",
    "magsafe-charging": "No plug, no wires touching, yet the battery fills. How does power jump the gap? Build MagSafe charging and watch it flow.",
    "microphone-adc": "How does a clap turn into numbers? Build a microphone and its ADC, press Run and follow the sound into bits, step by step.",
    "oil": "Engine parts spin against each other thousands of times a minute. So why don't they wear out? See how a thin film of oil protects the engine.",
    "rocket-engine": "This rocket weighs 549 tonnes, yet nine engines lift it. How can fire push that hard? Build a rocket engine and fire it up.",
    "smart-glasses": "They look like ordinary glasses, yet a screen floats in front of you. Where does it come from? Build smart glasses and see.",
    "solid-state-battery": "Your phone's battery holds a liquid that can burn. The next kind has none. Build a solid-state battery and see how it works.",
    "starting": "An engine can't start itself. It needs a push. Build a starter motor, turn the key and watch the battery crank the engine.",
    "steam-locomotive": "How does steam pull a train? Build a steam locomotive part by part, press Run and follow the fire all the way to the wheels.",
    "steering": "Turn one small wheel and the whole car turns. How? Build a rack and pinion, then turn the steering wheel yourself.",
    "suspension": "Roads are full of bumps. So why doesn't your car bounce like a ball? Build the suspension and watch the spring and shock work.",
    "tesla-fly": "Could a car hover on air? Build the Tesla Roadster's air tanks and nozzles, press Run and see the idea behind the claim.",
    "tesla-launch": "Tesla says the new Roadster goes 0 to 60 mph in under a second. How? Build its motors and fans and watch the launch.",
    "tesla-wall": "Can a car drive up a wall and hang upside down? Build the Tesla Roadster's fans and skirts and see the idea at work.",
    "turbo": "How can a small engine make big power? Build a turbocharger, press Run and watch hot exhaust spin the turbine.",
    "vacuum-cleaner": "A vacuum doesn't really suck up dirt: the air around it pushes it in. Build a vacuum cleaner and watch the air do the work.",
    "valves": "Each valve opens at exactly the right moment, up to 50 times a second. Build the valve train and watch the camshaft time it.",
    "washing-machine": "How does a washing machine get clothes clean? Build one part by part, press Run and watch a whole wash, step by step.",
    "coffee-roasting": "Green beans go in. Brown, crackling beans come out. What happens in between? Build a drum roaster, press Run and watch them crack.",
    "coffee-grinder": "A roasted bean is as hard as a pebble. So how do you crush it without ruining the flavour? Build a burr grinder and run it.",
    "espresso-shot": "Hot water through ground coffee in just 25 seconds. So how is a great espresso made? Build the machine and pull a shot.",
    "steam-wand": "Steam is just hot water vapour. So how does it turn cold milk into silky foam? Build a steam wand, press Run and watch.",
    "wifi-router": "A Wi-Fi router talks to your phone without a single wire. How? Build a router part by part and watch the data fly.",
    "wireless-earphones": "Wireless earphones play music with no wire at all. So how does the sound get in? Build a pair and follow the music.",
}

# long video YouTube ID -> its title on YouTube
LONG = {
    "gcKSmrLhywU": "How a Car Works: Every System Inside, Brought to Life",
    "7TVRQF6-Vhg": "How Can a Car Hang Upside Down? Tesla Roadster Explained",
    "z-F_GAd72sY": "From Green Bean to Latte: How Coffee Works",
}

# page slug -> the long video its Short is a chapter of
FULL = {
    **{s: "gcKSmrLhywU" for s in ("car-intro", "starting", "engine", "valves", "fuel-injection", "ignition", "turbo",
                                  "exhaust", "cooling", "oil", "clutch", "gearbox", "differential", "brakes",
                                  "steering", "suspension", "car-together")},
    **{s: "7TVRQF6-Vhg" for s in ("tesla-wall", "tesla-fly", "tesla-launch")},
    **{s: "z-F_GAd72sY" for s in ("coffee-roasting", "coffee-grinder", "espresso-shot", "steam-wand")},
}
