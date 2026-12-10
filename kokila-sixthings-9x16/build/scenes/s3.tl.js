      /* Scene 3 BHAY (fear). Face blends: hopeful -> fear (ff; small pupils, a slow shiver) -> sad with a tear (sad).
         Doors d0..d4 are at x = -3, -1.5, 0, 1.5, 3; the hero stops at x = -0.5. */
      const S = { az: 8 * D, el: 6 * D, dist: 5.6, tx: -1.5, ty: 1.9, tz: 0, shake: 0, hx: -2.0, walk: 0, step: 1, shadow: 0, fear: 0, grey: 0, stone: 0, land: 0, sad: 0,
                  d0: 0, d1: 0, d2: 0, d3: 0, d4: 0, l0: 0, l1: 0, l2: 0, l3: 0, l4: 0, ff: 0, gx: 0, gy: 0, tearY: 0, pop: 0 };
      // steps forward, hopeful (medium shot tracking the walk, under the card)
      tl.to(S, { hx: -0.5, duration: 1.75, ease: "sine.out" }, 0); tl.to(S, { walk: 7.6, duration: 1.75, ease: "none" }, 0);
      tl.to(S, { tx: 0.0, dist: 5.2, duration: 1.75, ease: "sine.out" }, 0);
      tl.to(S, { step: 0, duration: 0.35, ease: "sine.inOut" }, 1.45);
      // "It is so destructive": the shadow grows behind; (cut) close on the fearful face
      tl.to(S, { shadow: 1, duration: 1.3, ease: "power2.out" }, 1.55);
      tl.set(S, { dist: 3.9, az: 10 * D, el: 3 * D, tx: -0.38, ty: 1.95, tz: -0.1 }, 1.9);
      tl.to(S, { dist: 3.6, duration: 1.28, ease: "none" }, 1.91);
      tl.to(S, { fear: 1, ff: 1, duration: 0.25, ease: "power2.out" }, 1.95);
      pop(1.95, 1);
      tl.to(S, { gx: -0.9, gy: 0.3, duration: 0.2, ease: "sine.inOut" }, 2.55); tl.to(S, { gx: 0.9, duration: 0.2, ease: "sine.inOut" }, 2.9);
      // "prevents possibilities..." (cut wide, short): three doors swing shut and lock
      tl.set(S, { dist: 9.4, az: 0, el: 8 * D, tx: 0.3, ty: 1.6, tz: -0.3 }, 3.2);
      [[0, 3.5], [4, 3.91], [3, 4.34], [1, 4.79], [2, 5.24]].forEach(([i, t]) => {
        tl.to(S, { ["d" + i]: 1, duration: 0.3, ease: "power2.in" }, t - 0.3);
        tl.to(S, { shake: 0.7, duration: 0.08, ease: "sine.out" }, t); tl.to(S, { shake: 0, duration: 0.3, ease: "sine.inOut" }, t + 0.08);
        tl.to(S, { ["l" + i]: 1, duration: 0.3, ease: "power2.out" }, t + 0.04); });
      // "...even before they begin" (cut close): the last two doors shut right behind him; he flinches
      tl.set(S, { dist: 4.4, az: 6 * D, el: 3 * D, tx: -0.45, ty: 1.75, tz: -0.2 }, 4.5);
      tl.to(S, { gx: -0.9, duration: 0.2, ease: "sine.inOut" }, 4.55); tl.to(S, { gx: 0.9, duration: 0.2, ease: "sine.inOut" }, 5.0);
      [4.79, 5.24].forEach((t) => { tl.to(S, { pop: 0.8, duration: 0.1, ease: "sine.out" }, t); tl.to(S, { pop: 0, duration: 0.3, ease: "sine.inOut" }, t + 0.1); });
      // "and leaves you with regret": one slow move to the end framing; grey, sad with a tear; the stone lands half a second before the cut
      tl.to(S, { dist: 5.2, tx: 0.3, ty: 1.22, az: -4 * D, duration: 1.15, ease: "sine.inOut" }, 5.8);
      tl.to(S, { grey: 1, duration: 0.7, ease: "power1.inOut" }, 6.05);
      tl.to(S, { fear: 0, sad: 1, shadow: 0.55, gx: 0, duration: 0.45, ease: "power2.out" }, 6.05);
      tl.to(S, { tearY: 1, duration: 1.1, ease: "power1.in" }, 6.4);
      tl.to(S, { stone: 1, duration: 0.42, ease: "power2.in" }, 6.58);
      tl.to(S, { land: 1, duration: 0.08, ease: "sine.out" }, 7.0); tl.to(S, { land: 0, duration: 0.4, ease: "sine.inOut" }, 7.08);
      tl.to(S, { shake: 1, duration: 0.08, ease: "sine.out" }, 7.0); tl.to(S, { shake: 0, duration: 0.4, ease: "sine.inOut" }, 7.08);
      tl.to(S, { pop: -0.7, duration: 0.1, ease: "sine.out" }, 7.0); tl.to(S, { pop: 0, duration: 0.4, ease: "sine.inOut" }, 7.1);
