"""The cut plan for the seven Area 51 shorts. All times are seconds in the SOURCE clip (src/cN.mp4).

keep     the stretches of the clip that stay, back to back (everything else is trimmed: dead air, repeats)
face     where the vlogger is on camera talking: only there the picture gets its small punch-ins
inserts  3D shots laid over a talking stretch: (shot, from, to, transition). They cover the picture, the voice runs on.
tail     seconds the last insert runs on after the clip's own last frame
frames   how many frames the source clip has (30 fps); kept ranges are clamped to it
title    the hook lines shown over the first seconds
"""
CLIPS = {
    "c1": dict(
        frames=1255,
        title=["AREA 51", "USA KI SABSE SECRET JAGAH"], zoom=1.07, origin="50% 36%",
        keep=[[0, 41.9]], face=[[14.97, 24.97], [36.13, 41.9]],
        inserts=[("baseair", 15.4, 18.95, "zoom"), ("hangar", 26.0, 29.7, "whip"), ("crash", 29.7, 33.53, "flash"), ("scan", 36.13, 40.0, "zoom")],
    ),
    "c2": dict(
        frames=1578,
        title=["FINALLY...", "AREA 51 PAHUNCH GAYA?!"], zoom=1.09, origin="50% 38%",
        keep=[[0, 4.83], [7.0, 13.08], [17.54, 18.35], [19.3, 23.56], [28.15, 31.76], [35.8, 38.3], [40.15, 43.75], [44.85, 47.25], [48.2, 52.69]],
        hide=[[15.4, 25.3, 1712]],                              # the source's own subtitle strip, cut off at both ends
        face=[[0, 35.6]],
        inserts=[("gateday", 2.3, 4.83, "zoom"), ("dirt", 19.5, 22.75, "whip")],
    ),
    "c3": dict(
        frames=1351,
        title=["YAHAN GPS BHI", "KAAM NAHI KARTA"], zoom=1.09, origin="50% 38%",
        keep=[[4.64, 5.38], [5.82, 17.8], [18.4, 45.12]], face=[[0, 18.2], [20.45, 45.12]],
        inserts=[("gpslost", 6.9, 10.12, "zoom"), ("phonegps", 11.8, 15.6, "whip"), ("ufo", 20.45, 23.9, "flash"), ("basehide", 28.4, 32.3, "zoom"),
                 ("dirtair", 34.0, 38.78, "whip"), ("phonesim", 40.6, 44.25, "zoom")],
    ),
    "c4": dict(
        frames=1296,
        title=["AREA 51 KA GATE", "ACHANAK BAND HO GAYA"], hook_top=800, zoom=1.07, origin="50% 40%",
        keep=[[0, 43.2]], face=[[17, 43.2]], tail=.7,
        inserts=[("gateclose", 17.0, 21.0, "flash"), ("watch", 26.6, 31.35, "zoom"), ("alert", 36.25, 39.0, "whip"), ("leave", 41.2, 43.9, "zoom")],
    ),
    "c5": dict(
        frames=1409,
        title=["AREA 51 KI ALIEN SHOP", "2 BAATEIN SAMAJH NAHI AAYI"], hook_top=345, zoom=1.05, origin="50% 40%",
        keep=[[0, 5.16], [6.02, 12.9], [13.3, 29.24], [29.7, 30.58], [31.82, 47.04]], face=[[0.73, 47.04]],
        inserts=[("shopair", 6.1, 9.2, "zoom"), ("baseair", 13.4, 17.7, "whip"), ("shop", 19.6, 23.9, "zoom"), ("souvenir", 31.9, 36.5, "whip"),
                 ("crash", 40.4, 43.9, "flash")],
    ),
    "c6": dict(
        frames=844,
        title=["KYA ALIENS MERI", "BAAT SUN RAHE HAIN?"], zoom=1.05, origin="50% 44%",
        keep=[[0, 21.76], [22.2, 28.2]], face=[[0.57, 25.03]],
        inserts=[("sensor", 4.3, 7.1, "zoom"), ("hangar", 9.0, 12.4, "whip"), ("decode", 15.6, 18.9, "flash"), ("cams", 20.2, 23.4, "zoom")],
    ),
    "c7": dict(
        frames=1944,
        title=["LOG MERA", "MAZAAK UDAATE THE"], zoom=1.05, origin="50% 44%",
        keep=[[0.44, 16.8], [17.26, 18.62], [23.12, 34.06], [34.94, 36.76], [37.26, 60.2], [62.5, 64.84]],
        face=[[0, 21.17], [27, 52.6], [56, 62.5]],
        inserts=[("ufo", 4.0, 6.85, "zoom"), ("scan", 10.1, 13.05, "whip"), ("basenight", 15.4, 18.62, "zoom"), ("phonemap", 42.1, 47.0, "whip"),
                 ("dirtair", 56.2, 60.2, "zoom")],
    ),
}
