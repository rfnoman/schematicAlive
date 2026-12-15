// Written by build_index.py: do not edit by hand.
// Each page opens at its YouTube release time (GMT+6). Before that the page and its files answer 404,
// except poster.jpg, which the home page shows blurred.
const RELEASE = {
 "air-conditioner": "2026-11-25T12:06:00+06:00",
 "air-cooler": "2026-11-25T12:07:00+06:00",
 "air-fryer": "2026-11-25T12:01:00+06:00",
 "automatic-watch": "2026-11-25T12:00:00+06:00",
 "brakes": "2026-12-14T00:00:00+06:00",
 "car-intro": "2026-11-29T23:30:00+06:00",
 "car-together": "2026-12-16T23:00:00+06:00",
 "clutch": "2026-12-10T23:00:00+06:00",
 "coffee-grinder": "2026-12-30T23:00:00+06:00",
 "coffee-roasting": "2026-12-29T23:00:00+06:00",
 "cooling": "2026-12-07T23:00:00+06:00",
 "differential": "2026-12-12T23:00:00+06:00",
 "edison-bulb": "2026-12-25T23:00:00+06:00",
 "engine": "2026-12-01T23:00:00+06:00",
 "espresso-shot": "2026-12-31T23:00:00+06:00",
 "exhaust": "2026-12-18T23:00:00+06:00",
 "foldable-screen": "2026-12-22T23:00:00+06:00",
 "fridge": "2026-11-26T12:01:00+06:00",
 "fuel-injection": "2026-12-03T23:00:00+06:00",
 "gearbox": "2026-12-11T23:00:00+06:00",
 "headphone-dac": "2026-11-25T12:02:00+06:00",
 "hearing-aid": "2026-12-19T23:00:00+06:00",
 "ignition": "2026-12-17T23:00:00+06:00",
 "key-and-lock": "2026-12-24T23:00:00+06:00",
 "led-bulb": "2026-12-26T23:00:00+06:00",
 "lighter": "2026-12-28T23:00:00+06:00",
 "magsafe-charging": "2026-12-27T23:00:00+06:00",
 "microphone-adc": "2026-11-25T12:03:00+06:00",
 "oil": "2026-12-09T23:00:00+06:00",
 "rocket-engine": "2026-12-20T23:00:00+06:00",
 "smart-glasses": "2026-12-21T23:00:00+06:00",
 "solid-state-battery": "2026-12-23T23:00:00+06:00",
 "starting": "2026-11-30T23:00:00+06:00",
 "steam-locomotive": "2026-11-25T12:05:00+06:00",
 "steam-wand": "2027-01-01T23:00:00+06:00",
 "steering": "2026-12-14T23:00:00+06:00",
 "suspension": "2026-12-15T23:00:00+06:00",
 "tesla-fly": "2026-12-06T23:00:00+06:00",
 "tesla-launch": "2026-12-08T23:00:00+06:00",
 "tesla-wall": "2026-12-04T23:00:00+06:00",
 "turbo": "2026-12-05T23:00:00+06:00",
 "vacuum-cleaner": "2026-11-27T12:00:00+06:00",
 "valves": "2026-12-02T23:00:00+06:00",
 "washing-machine": "2026-11-25T12:04:00+06:00",
 "wifi-router": "2026-11-28T23:00:00+06:00",
 "wireless-earphones": "2026-11-26T12:00:00+06:00"
};
const TITLE = {"air-conditioner": "Air Conditioner", "air-cooler": "Air Cooler", "air-fryer": "Air Fryer", "automatic-watch": "Automatic Watch", "brakes": "Brakes", "car-intro": "How a Car Works", "car-together": "All Together", "clutch": "Clutch", "coffee-grinder": "Burr Grinder", "coffee-roasting": "Coffee Roasting", "cooling": "Engine Cooling", "differential": "Differential", "edison-bulb": "Edison Bulb", "engine": "Car Engine", "espresso-shot": "Espresso Shot", "exhaust": "Exhaust", "foldable-screen": "Foldable Screen", "fridge": "Fridge", "fuel-injection": "Fuel Injection", "gearbox": "Gearbox", "headphone-dac": "Headphone DAC", "hearing-aid": "Hearing Aid", "ignition": "Ignition", "key-and-lock": "Key and Lock", "led-bulb": "LED Bulb", "lighter": "Lighter", "magsafe-charging": "MagSafe Charging", "microphone-adc": "Microphone ADC", "oil": "Engine Oil", "rocket-engine": "Rocket Engine", "smart-glasses": "Smart Glasses", "solid-state-battery": "Solid-State Battery", "starting": "Starter Motor", "steam-locomotive": "Steam Locomotive", "steam-wand": "Milk Frothing", "steering": "Steering", "suspension": "Suspension", "tesla-fly": "How It Flies", "tesla-launch": "Under 1 Second", "tesla-wall": "Tesla Roadster", "turbo": "Turbocharger", "vacuum-cleaner": "Vacuum Cleaner", "valves": "Valve Timing", "washing-machine": "Washing Machine", "wifi-router": "Wi-Fi Router", "wireless-earphones": "Wireless Earphones"};

function closedPage(slug, t) {
  const day = new Date(t).toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric', timeZone: 'Asia/Dhaka' });
  return `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex"><title>Coming soon | Schematic Alive</title><link rel="icon" href="/assets/logo-gear.png">
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;font-family:"Helvetica Neue",Helvetica,Arial,sans-serif;color:#000;
background:#fff linear-gradient(rgba(191,191,191,.45) 2px,transparent 2px) 0 0/270px 270px,linear-gradient(90deg,rgba(191,191,191,.45) 2px,transparent 2px) 0 0/270px 270px,
linear-gradient(rgba(191,191,191,.2) 1px,transparent 1px) 0 0/54px 54px,linear-gradient(90deg,rgba(191,191,191,.2) 1px,transparent 1px) 0 0/54px 54px}
main{text-align:center;padding:24px;max-width:560px}img{width:64px}h1{font-size:40px;margin:12px 0 8px}p{font-size:20px;line-height:1.4}
a{display:inline-block;margin-top:12px;padding:12px 20px;border:2px solid #000;border-radius:10px;color:#000;font-weight:700;text-decoration:none}</style></head>
<body><main><img src="/assets/logo-gear.png" alt=""><h1>Not out yet</h1><p>${TITLE[slug] || 'This machine'} comes out on ${day}. Come back then to build it and run it.</p>
<a href="/#machines">See the machines that are out</a></main></body></html>`;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const m = url.pathname.match(/^\/([a-z0-9-]+)(\/|$)/);
    if (m && RELEASE[m[1]] && Date.now() < Date.parse(RELEASE[m[1]]) && !url.pathname.endsWith('/poster.jpg')) {
      return new Response(closedPage(m[1], RELEASE[m[1]]), { status: 404,
        headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' } });
    }
    return env.ASSETS.fetch(request);
  },
};
