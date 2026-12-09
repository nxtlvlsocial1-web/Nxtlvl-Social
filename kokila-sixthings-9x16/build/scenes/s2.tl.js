      /* Scene 2 TANDRA (fake busyness): frantic treadmill, flying tasks, PROGRESS stuck at 0%, years flipping, exhausted. */
      const S = { az: 24 * D, el: 12 * D, dist: 9.6, tx: 0, ty: 1.75, tz: -0.3, shake: 0, phase: 0, run: 1, slump: 0, items: 0, sweat: 1, bar: 0, zero: 0, year: 0, yearIn: 0,
                  eye: 0, wide: 0.7, brow: 1, mOpen: 0.5, mW: 0.9, smile: 0, teeth: 1 };
      tl.to(S, { phase: 19 * 6.2, duration: 6.2, ease: "none" }, 0);
      tl.to(S, { phase: 19 * 6.2 + 7.5, duration: 1.4, ease: "power2.out" }, 6.2);
      tl.to(S, { items: 1, duration: 0.6, ease: "back.out(1.4)" }, 0.1);
      tl.to(S, { dist: 8.6, duration: 2.2, ease: "power1.out" }, 0);
      // "You stay busy all day": close on the frantic face
      tl.to(S, { dist: 4.3, az: 16 * D, el: 5 * D, ty: 2.1, tz: 0.1, duration: 0.5, ease: "power3.inOut" }, 2.38);
      [2.6, 3.3].forEach((t, i) => { tl.to(S, { bar: 0.1 + i * 0.03, duration: 0.14, ease: "power2.out" }, t); tl.to(S, { bar: 0, duration: 0.22, ease: "bounce.out" }, t + 0.16); });
      // "but productivity is zero": wide on the PROGRESS sign, 0% pulses red
      tl.to(S, { dist: 8.8, az: 8 * D, el: 7 * D, ty: 1.95, tz: -0.5, duration: 0.55, ease: "power3.inOut" }, 3.78);
      tl.to(S, { bar: 0.16, duration: 0.2, ease: "power2.out" }, 4.3); tl.to(S, { bar: 0, duration: 0.3, ease: "bounce.out" }, 4.52);
      tl.set(S, { zero: 1, shake: 1 }, 5.04); tl.to(S, { zero: 0.35, shake: 0, duration: 0.5, ease: "power2.out" }, 5.05);
      // "You just waste years": year counter races while the bar stays at 0
      tl.to(S, { tx: -0.45, az: 2 * D, duration: 0.5, ease: "power2.inOut" }, 5.55);
      tl.to(S, { items: 0.6, duration: 0.5 }, 5.55);
      tl.to(S, { yearIn: 1, duration: 0.3, ease: "back.out(2)" }, 5.7);
      tl.to(S, { year: 11, duration: 1.75, ease: "power1.in" }, 5.92);
      tl.to(S, { bar: 0.06, duration: 0.12 }, 6.5); tl.to(S, { bar: 0, duration: 0.2, ease: "bounce.out" }, 6.63);
      // slows, ends exhausted
      tl.to(S, { run: 0, duration: 1.1, ease: "power2.inOut" }, 6.25);
      tl.to(S, { slump: 1, sweat: 0.4, duration: 0.8, ease: "power2.inOut" }, 6.7);
      tl.to(S, { eye: 0.6, wide: 0, brow: 0.35, mOpen: 0.65, mW: 0.7, duration: 0.5, ease: "power2.out" }, 6.7);
      tl.set(S, { teeth: 0 }, 6.75);
      tl.to(S, { zero: 1, duration: 0.15 }, 7.45);
      tl.to(S, { dist: 7.4, ty: 1.85, duration: 0.9, ease: "power2.inOut" }, 6.9);
