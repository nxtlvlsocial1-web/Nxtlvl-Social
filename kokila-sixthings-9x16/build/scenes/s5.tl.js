      /* Scene 5 ALASYA (laziness). Shots joined by cuts, each with only a slow drift: medium | close (the yawn) | the dream bubble | close (blank face + calendar).
         Face blends: bored -> yawn (yw) -> bored -> blank indifferent (bl). */
      const S = { az: 10 * D, el: 6 * D, dist: 4.75, tx: 0.2, ty: 1.95, tz: -0.4, shake: 0, yawn: 0, bubIn: 0, bub: 0, fizz: 0, cal: 0, n3: 0, n2: 0, n1: 0, bl: 0, gy: -0.6, pop: 0, show: 0 };
      tl.to(S, { dist: 4.6, duration: 1.04, ease: "none" }, 0);
      // (cut) big yawn, close on the face; the phone drops to his knee, screen towards us
      tl.set(S, { dist: 3.65, az: 6 * D, el: 3 * D, tx: 0.22, ty: 1.86, tz: -0.2, show: 1 }, 1.05);
      tl.to(S, { dist: 3.5, duration: 1.03, ease: "none" }, 1.06);
      tl.to(S, { yawn: 1, duration: 0.55, ease: "sine.inOut" }, 1.08);
      tl.to(S, { pop: -0.7, duration: 0.5, ease: "sine.inOut" }, 1.1); tl.to(S, { pop: 0, duration: 0.4, ease: "sine.inOut" }, 1.7);
      tl.to(S, { yawn: 0, duration: 0.4, ease: "sine.inOut" }, 1.7);
      // "It keeps your dreams in the future" (cut): dream bubble with a rocket, 3 2 1 ... fizzle. He glances up at it, unimpressed
      tl.set(S, { dist: 5.7, az: 4 * D, el: 6 * D, tx: -0.18, ty: 2.2, tz: -0.5, show: 0, bubIn: 1 }, 2.1);
      tl.to(S, { gy: 0.7, duration: 0.45, ease: "sine.inOut" }, 2.25);
      [["n3", 2.24, 2.68], ["n2", 2.70, 3.28], ["n1", 3.30, 3.72]].forEach(([k, a, b]) => { tl.to(S, { [k]: 1, duration: 0.2, ease: "power2.out" }, a); tl.to(S, { [k]: 0, duration: 0.14, ease: "sine.in" }, b - 0.14); });
      tl.to(S, { fizz: 1, duration: 0.9, ease: "none" }, 3.74);
      // "without action, nothing changes" (cut): the blank, indifferent face; the dream drifts off; empty calendar pages drop behind him
      tl.to(S, { gy: -0.6, bl: 1, duration: 0.4, ease: "sine.inOut" }, 3.95);
      tl.to(S, { bub: 1, duration: 2.2, ease: "sine.inOut" }, 4.06);
      tl.set(S, { dist: 4.15, tx: 0.55, ty: 1.95, tz: -0.4, az: 0 }, 4.4);
      tl.to(S, { dist: 3.95, duration: 1.9, ease: "none" }, 4.41);
      tl.to(S, { cal: 6, duration: 1.95, ease: "none" }, 4.3);
