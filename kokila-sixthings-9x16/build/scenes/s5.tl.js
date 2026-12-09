      /* Scene 5 ALASYA (laziness): slumped on the couch scrolling; the dream rocket counts 3, 2, 1 and fizzles; the dream drifts away. */
      const S = { az: 10 * D, el: 9 * D, dist: 7.6, tx: 0.1, ty: 1.75, tz: -0.4, shake: 0, yawn: 0, bubIn: 0, bub: 0, fizz: 0, cal: 0, n3: 0, n2: 0, n1: 0,
                  eye: 0.5, brow: 0, mOpen: 0.18, mW: 0.6, smile: -0.4, squeeze: 0 };
      tl.to(S, { dist: 7.0, duration: 1.0, ease: "power1.out" }, 0);
      // yawn (close on the bored face)
      tl.to(S, { dist: 4.0, az: 6 * D, el: 4 * D, tx: 0.2, ty: 1.72, tz: -0.2, duration: 0.5, ease: "power3.inOut" }, 1.0);
      tl.to(S, { yawn: 1, eye: 1, squeeze: 0.8, brow: 0.9, mOpen: 1.35, mW: 0.95, duration: 0.3, ease: "power2.inOut" }, 1.15);
      tl.to(S, { yawn: 0, eye: 0.55, squeeze: 0, brow: 0, mOpen: 0.18, mW: 0.6, duration: 0.3, ease: "power2.inOut" }, 1.8);
      // "It keeps your dreams in the future": dream bubble with a rocket, countdown 3 2 1 ... fizzle
      tl.to(S, { dist: 8.3, az: 4 * D, el: 8 * D, tx: -0.1, ty: 2.1, tz: -0.5, duration: 0.5, ease: "power3.inOut" }, 2.05);
      tl.to(S, { bubIn: 1, duration: 0.4, ease: "back.out(1.8)" }, 2.0);
      [["n3", 2.24, 2.68], ["n2", 2.70, 3.28], ["n1", 3.30, 3.72]].forEach(([k, a, b]) => { tl.to(S, { [k]: 1, duration: 0.14, ease: "back.out(3)" }, a); tl.to(S, { [k]: 0, duration: 0.08 }, b - 0.08); });
      tl.to(S, { fizz: 1, duration: 0.9, ease: "none" }, 3.74);
      // "without action, nothing changes": the dream drifts away and shrinks; the calendar flips empty pages
      tl.to(S, { bub: 1, duration: 2.2, ease: "power1.inOut" }, 4.06);
      tl.to(S, { tx: 0.35, dist: 8.6, duration: 0.8, ease: "power2.inOut" }, 4.1);
      tl.to(S, { cal: 6, duration: 1.95, ease: "none" }, 4.3);
      tl.to(S, { eye: 0.72, duration: 1.2 }, 4.6);
