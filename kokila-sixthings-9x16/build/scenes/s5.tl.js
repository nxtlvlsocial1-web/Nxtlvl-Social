      /* Scene 5 ALASYA (laziness). Face blends: bored -> yawn (yw) -> bored -> blank indifferent (bl). */
      const S = { az: 10 * D, el: 6 * D, dist: 5.0, tx: 0.2, ty: 1.95, tz: -0.4, shake: 0, yawn: 0, bubIn: 0, bub: 0, fizz: 0, cal: 0, n3: 0, n2: 0, n1: 0, bl: 0, gy: -0.6, pop: 0, show: 0 };
      tl.to(S, { dist: 4.6, duration: 0.98, ease: "sine.out" }, 0);
      // big yawn (close on the face); the phone drops to his knee, screen towards us
      tl.to(S, { dist: 3.6, az: 6 * D, el: 3 * D, tx: 0.22, ty: 1.86, tz: -0.2, duration: 0.8, ease: "sine.inOut" }, 1.0);
      tl.to(S, { yawn: 1, duration: 0.36, ease: "sine.inOut" }, 1.12); tl.to(S, { show: 1, duration: 0.55, ease: "sine.inOut" }, 1.05);
      tl.to(S, { pop: -1, duration: 0.3, ease: "power2.out" }, 1.12); tl.to(S, { pop: 0, duration: 0.3, ease: "power2.inOut" }, 1.75);
      tl.to(S, { yawn: 0, duration: 0.3, ease: "power2.inOut" }, 1.78);
      // "It keeps your dreams in the future" (cut): dream bubble with a rocket, 3 2 1 ... fizzle. He glances up at it, unimpressed
      tl.set(S, { dist: 5.7, az: 4 * D, el: 6 * D, tx: -0.18, ty: 2.2, tz: -0.5 }, 2.1);
      tl.to(S, { show: 0, duration: 0.5, ease: "sine.inOut" }, 2.1);
      tl.to(S, { bubIn: 1, duration: 0.4, ease: "power2.out" }, 2.0);
      tl.to(S, { gy: 0.7, duration: 0.25 }, 2.3);
      [["n3", 2.24, 2.68], ["n2", 2.70, 3.28], ["n1", 3.30, 3.72]].forEach(([k, a, b]) => { tl.to(S, { [k]: 1, duration: 0.2, ease: "power2.out" }, a); tl.to(S, { [k]: 0, duration: 0.14, ease: "sine.in" }, b - 0.14); });
      tl.to(S, { fizz: 1, duration: 0.9, ease: "none" }, 3.74);
      // "without action, nothing changes": the dream drifts away; push in on the blank, indifferent face; the calendar flips empty pages behind him
      tl.to(S, { gy: -0.6, bl: 1, duration: 0.4, ease: "sine.inOut" }, 3.95);
      tl.to(S, { bub: 1, duration: 2.2, ease: "power1.inOut" }, 4.06);
      tl.to(S, { dist: 4.0, tx: 0.55, ty: 1.95, tz: -0.4, az: 0, duration: 1.5, ease: "sine.inOut" }, 4.15);
      tl.to(S, { cal: 6, duration: 1.95, ease: "none" }, 4.3);
