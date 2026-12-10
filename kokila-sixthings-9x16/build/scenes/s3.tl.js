      /* Scene 3 BHAY (fear). Shots joined by cuts, each with only a slow drift. Face blends: hopeful -> fear (ff; small pupils, a slow shiver) -> sad with a tear (sad).
         Doors d0..d4 are at x = -3, -1.5, 0, 1.5, 3; the hero stops at x = -0.5. */
      const S = { az: 8 * D, el: 6 * D, dist: 5.4, tx: -0.35, ty: 1.9, tz: 0, shake: 0, hx: -0.82, walk: 0, step: 1, shadow: 0, fear: 0, grey: 0, stone: 0, land: 0, sad: 0,
                  d0: 0, d1: 0, d2: 0, d3: 0, d4: 0, l0: 0, l1: 0, l2: 0, l3: 0, l4: 0, ff: 0, gx: 0, gy: 0, tearY: 0, pop: 0, label: 0 };
      // two hopeful steps forward (static medium shot, under the card)
      tl.to(S, { hx: -0.5, duration: 1.6, ease: "sine.inOut" }, 0); tl.to(S, { walk: 6.283, duration: 1.6, ease: "none" }, 0);
      tl.to(S, { dist: 5.2, duration: 1.88, ease: "none" }, 0);
      tl.to(S, { step: 0, duration: 0.4, ease: "sine.inOut" }, 1.4);
      // "It is so destructive": the shadow grows behind; (cut) close on the fearful face
      tl.to(S, { shadow: 1, duration: 1.5, ease: "sine.inOut" }, 1.4);
      tl.set(S, { dist: 3.9, az: 10 * D, el: 3 * D, tx: -0.38, ty: 1.95, tz: -0.1 }, 1.9);
      tl.to(S, { dist: 3.65, duration: 1.28, ease: "none" }, 1.91);
      tl.to(S, { fear: 1, duration: 0.9, ease: "sine.inOut" }, 1.45);
      tl.to(S, { ff: 1, duration: 0.45, ease: "sine.inOut" }, 1.93);
      pop(1.97, 0.4);
      tl.to(S, { gx: -0.8, gy: 0.3, duration: 0.42, ease: "sine.inOut" }, 2.4); tl.to(S, { gx: 0.8, duration: 0.5, ease: "sine.inOut" }, 2.82);
      // "prevents possibilities ... even before they begin" (cut wide, slow push): all five doors swing shut and lock, one after another
      tl.set(S, { dist: 9.4, az: 0, el: 8 * D, tx: 0.3, ty: 1.6, tz: -0.3 }, 3.2);
      tl.to(S, { dist: 8.95, duration: 2.08, ease: "none" }, 3.21);
      [[0, 3.56], [4, 3.94], [3, 4.34], [1, 4.79], [2, 5.24]].forEach(([i, t]) => {
        tl.to(S, { ["d" + i]: 1, duration: 0.34, ease: "sine.in" }, t - 0.34);
        tl.to(S, { shake: 1, duration: 0.08, ease: "sine.out" }, t); tl.to(S, { shake: 0, duration: 0.28, ease: "sine.inOut" }, t + 0.08);
        tl.to(S, { ["l" + i]: 1, duration: 0.36, ease: "sine.inOut" }, t + 0.04); });
      // (cut close, right after the last slam): shut in, in the dark; a slow, frightened glance
      tl.set(S, { dist: 4.4, az: 6 * D, el: 3 * D, tx: -0.45, ty: 1.75, tz: -0.2 }, 5.3);
      tl.to(S, { gx: -0.8, duration: 0.45, ease: "sine.inOut" }, 5.36);
      // "and leaves you with regret" (cut to the end framing): grey, sad with a tear; the stone lands half a second before the cut
      tl.set(S, { dist: 5.3, tx: 0.3, ty: 1.22, az: -4 * D }, 5.9);
      tl.to(S, { dist: 5.15, duration: 1.6, ease: "none" }, 5.91);
      tl.to(S, { grey: 1, duration: 0.7, ease: "power1.inOut" }, 6.05);
      tl.to(S, { fear: 0, duration: 1.5, ease: "sine.inOut" }, 5.4);
      tl.to(S, { sad: 1, shadow: 0.55, gx: 0, duration: 0.9, ease: "sine.inOut" }, 5.95);
      tl.to(S, { tearY: 1, duration: 1.1, ease: "power1.in" }, 6.4);
      tl.to(S, { stone: 1, duration: 0.4, ease: "sine.inOut" }, 6.6);
      tl.to(S, { label: 1, duration: 0.25, ease: "sine.inOut" }, 6.98);
      tl.to(S, { land: 1, duration: 0.1, ease: "sine.out" }, 7.0); tl.to(S, { land: 0, duration: 0.4, ease: "sine.inOut" }, 7.1);
      tl.to(S, { shake: 1, duration: 0.08, ease: "sine.out" }, 7.0); tl.to(S, { shake: 0, duration: 0.4, ease: "sine.inOut" }, 7.08);
      tl.to(S, { pop: -0.7, duration: 0.1, ease: "sine.out" }, 7.0); tl.to(S, { pop: 0, duration: 0.4, ease: "sine.inOut" }, 7.1);
