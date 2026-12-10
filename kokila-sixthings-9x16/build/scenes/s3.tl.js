      /* Scene 3 BHAY (fear). Face blends: hopeful -> fear (ff; trembling mouth, tiny pupils) -> sad with a tear (sad).
         Doors d0..d4 are at x = -3, -1.5, 0, 1.5, 3; the hero stops at x = -0.5. */
      const S = { az: 8 * D, el: 6 * D, dist: 5.6, tx: -2.0, ty: 1.9, tz: 0, shake: 0, hx: -2.7, walk: 0, step: 1, shadow: 0, fear: 0, grey: 0, stone: 0, land: 0, sad: 0,
                  d0: 0, d1: 0, d2: 0, d3: 0, d4: 0, l0: 0, l1: 0, l2: 0, l3: 0, l4: 0, ff: 0, gx: 0, gy: 0, tearY: 0, pop: 0 };
      // steps forward, hopeful (medium shot tracking the walk, under the card)
      tl.to(S, { hx: -0.5, walk: 12, duration: 1.7, ease: "power1.out" }, 0);
      tl.to(S, { tx: 0.0, dist: 5.2, duration: 1.7, ease: "power1.out" }, 0);
      tl.to(S, { step: 0, duration: 0.3 }, 1.5);
      // "It is so destructive": the shadow grows behind; close on the fearful face
      tl.to(S, { shadow: 1, duration: 1.3, ease: "power2.out" }, 1.55);
      tl.to(S, { dist: 3.7, az: 10 * D, el: 3 * D, tx: -0.38, ty: 1.95, tz: -0.1, duration: 0.45, ease: "power3.inOut" }, 1.75);
      tl.to(S, { fear: 1, ff: 1, duration: 0.22, ease: "power2.out" }, 1.95);
      tl.to(S, { pop: 1, duration: 0.07 }, 1.95); tl.to(S, { pop: 0, duration: 0.4, ease: "elastic.out(1.2, 0.4)" }, 2.02);
      tl.to(S, { gx: -0.9, gy: 0.3, duration: 0.15 }, 2.35); tl.to(S, { gx: 0.9, duration: 0.15 }, 2.75);
      // "prevents possibilities..." (cut wide, short): three doors slam and lock
      tl.set(S, { dist: 9.4, az: 0, el: 8 * D, tx: 0.3, ty: 1.6, tz: -0.3 }, 3.2);
      [[0, 3.35], [4, 3.77], [3, 4.2], [1, 4.65], [2, 5.1]].forEach(([i, t]) => {
        tl.to(S, { ["d" + i]: 1, duration: 0.14, ease: "power3.in" }, t);
        tl.set(S, { shake: 1 }, t + 0.14); tl.to(S, { shake: 0, duration: 0.22, ease: "power2.out" }, t + 0.15);
        tl.to(S, { ["l" + i]: 1, duration: 0.25, ease: "back.out(3)" }, t + 0.16); });
      // "...even before they begin" (cut close): the last two doors slam right behind him; he flinches
      tl.set(S, { dist: 4.4, az: 6 * D, el: 3 * D, tx: -0.45, ty: 1.75, tz: -0.2 }, 4.5);
      tl.to(S, { gx: -0.9, duration: 0.12 }, 4.6); tl.to(S, { gx: 0.9, duration: 0.12 }, 5.05);
      [4.79, 5.24].forEach((t) => { tl.to(S, { pop: 0.8, duration: 0.06 }, t); tl.to(S, { pop: 0, duration: 0.3, ease: "power2.out" }, t + 0.06); });
      // "and leaves you with regret": grey, sad with a tear; the stone lands half a second before the cut
      tl.to(S, { dist: 4.3, tx: 0.0, ty: 1.42, az: -4 * D, duration: 0.6, ease: "power2.inOut" }, 5.8);
      tl.to(S, { grey: 1, duration: 0.7, ease: "power1.inOut" }, 6.05);
      tl.to(S, { fear: 0, sad: 1, shadow: 0.55, gx: 0, duration: 0.45, ease: "power2.out" }, 6.05);
      tl.to(S, { tearY: 1, duration: 1.1, ease: "power1.in" }, 6.4);
      tl.to(S, { stone: 1, duration: 0.3, ease: "power2.in" }, 6.7);
      tl.to(S, { dist: 5.2, tx: 0.3, ty: 1.22, duration: 0.5, ease: "power2.inOut" }, 6.55);
      tl.set(S, { land: 1 }, 7.0); tl.set(S, { shake: 1 }, 7.01); tl.to(S, { shake: 0, land: 0, duration: 0.4, ease: "power2.out" }, 7.02);
      tl.to(S, { pop: -0.8, duration: 0.06 }, 7.0); tl.to(S, { pop: 0, duration: 0.35, ease: "elastic.out(1.2, 0.4)" }, 7.06);
