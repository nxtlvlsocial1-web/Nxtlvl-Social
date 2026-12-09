      /* Scene 3 BHAY (fear): corridor of glowing doors, a shadow grows, doors slam and lock, REGRET drops. */
      const S = { az: 4 * D, el: 8 * D, dist: 10.8, tx: -0.2, ty: 1.75, tz: -0.3, shake: 0, hx: -2.7, walk: 0, step: 1, shadow: 0, fear: 0, grey: 0, stone: 0, land: 0, sad: 0,
                  d0: 0, d1: 0, d2: 0, d3: 0, d4: 0, l0: 0, l1: 0, l2: 0, l3: 0, l4: 0,
                  eye: 0, wide: 0.25, pupil: 1, brow: 0.5, mOpen: 0, mW: 0.6, smile: 0.9 };
      // steps forward, hopeful
      tl.to(S, { hx: -0.5, walk: 12, duration: 1.7, ease: "power1.out" }, 0);
      tl.to(S, { step: 0, duration: 0.3 }, 1.5);
      tl.to(S, { dist: 9.6, duration: 1.6, ease: "power1.out" }, 0);
      // "It is so destructive": shadow grows on the wall, face turns fearful (close-up)
      tl.to(S, { shadow: 1, duration: 1.3, ease: "power2.out" }, 1.55);
      tl.to(S, { dist: 4.9, az: 10 * D, el: 4 * D, tx: -0.3, ty: 2.05, tz: -0.2, duration: 0.55, ease: "power3.inOut" }, 1.75);
      tl.to(S, { fear: 1, wide: 1, pupil: 0.6, brow: 1, mOpen: 0.3, mW: 0.55, smile: -0.5, duration: 0.3, ease: "power2.out" }, 1.95);
      // "prevents possibilities even before they begin": doors slam and lock one by one
      tl.to(S, { dist: 10.6, az: 0, el: 8 * D, tx: 0, ty: 1.7, tz: -0.3, duration: 0.5, ease: "power3.inOut" }, 2.85);
      [3.35, 3.77, 4.2, 4.65, 5.1].forEach((t, i) => {
        tl.to(S, { ["d" + i]: 1, duration: 0.14, ease: "power3.in" }, t);
        tl.set(S, { shake: 1 }, t + 0.14); tl.to(S, { shake: 0, duration: 0.22, ease: "power2.out" }, t + 0.15);
        tl.to(S, { ["l" + i]: 1, duration: 0.25, ease: "back.out(3)" }, t + 0.16); });
      // "and leaves you with regret": grey, the stone drops, sad slump
      tl.to(S, { dist: 6.2, tx: 0.2, ty: 1.4, az: -4 * D, duration: 0.7, ease: "power2.inOut" }, 5.75);
      tl.to(S, { grey: 1, duration: 0.7, ease: "power1.inOut" }, 6.1);
      tl.to(S, { fear: 0, sad: 1, wide: 0, pupil: 1, eye: 0.4, mOpen: 0, smile: -1, shadow: 0.55, duration: 0.5, ease: "power2.out" }, 6.15);
      tl.to(S, { stone: 1, duration: 0.3, ease: "power2.in" }, 6.75);
      tl.set(S, { land: 1 }, 7.05); tl.set(S, { shake: 1 }, 7.06); tl.to(S, { shake: 0, land: 0, duration: 0.4, ease: "power2.out" }, 7.07);
