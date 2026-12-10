      /* Scene 2 TANDRA (fake busyness). Face blends: frantic (sweat, eyes dart up to the sign) -> exhausted (sigh). */
      const S = { az: 22 * D, el: 10 * D, dist: 7.6, tx: 0, ty: 1.9, tz: -0.2, shake: 0, phase: 0, run: 1, slump: 0, items: 0, sweat: 1, bar: 0, zero: 0, year: 0, yearIn: 0,
                  ex: 0, gy: 0, gx: 0, pop: 0, sigh: 0 };
      tl.to(S, { phase: 19 * 6.2, duration: 6.2, ease: "none" }, 0);
      tl.to(S, { phase: 19 * 6.2 + 7.5, duration: 1.4, ease: "power2.out" }, 6.2);
      tl.to(S, { items: 1, duration: 0.6, ease: "back.out(1.4)" }, 0.1);
      // short wide, then a medium close-up on the frantic face (under the card)
      tl.to(S, { dist: 4.2, az: 14 * D, el: 4 * D, ty: 1.98, tz: 0.1, duration: 0.7, ease: "power3.inOut" }, 0.75);
      tl.to(S, { dist: 3.8, duration: 2.2, ease: "none" }, 1.5);
      [2.6, 3.3].forEach((t, i) => { tl.to(S, { bar: 0.1 + i * 0.03, duration: 0.14, ease: "power2.out" }, t); tl.to(S, { bar: 0, duration: 0.22, ease: "bounce.out" }, t + 0.16); });
      // "but productivity is zero" (cut): the PROGRESS sign over his head; he glances up; 0% pulses red
      tl.set(S, { dist: 5.8, az: 6 * D, el: 6 * D, tx: 0, ty: 2.5, tz: -0.5 }, 3.8);
      tl.to(S, { gy: 1, duration: 0.2, ease: "power2.out" }, 4.0);
      tl.to(S, { bar: 0.16, duration: 0.2, ease: "power2.out" }, 4.3); tl.to(S, { bar: 0, duration: 0.3, ease: "bounce.out" }, 4.52);
      tl.set(S, { zero: 1, shake: 1 }, 5.04); tl.to(S, { zero: 0.35, shake: 0, duration: 0.5, ease: "power2.out" }, 5.05);
      tl.to(S, { pop: 1, duration: 0.07 }, 5.04); tl.to(S, { pop: 0, duration: 0.35, ease: "elastic.out(1.2, 0.4)" }, 5.11);
      // "You just waste years" (cut): the year counter races beside him
      tl.set(S, { dist: 4.9, az: 4 * D, el: 4 * D, tx: -0.62, ty: 1.98, tz: 0 }, 5.56);
      tl.to(S, { gy: 0, gx: -0.9, duration: 0.2 }, 5.6);
      tl.to(S, { items: 0.6, duration: 0.5 }, 5.55);
      tl.to(S, { yearIn: 1, duration: 0.3, ease: "back.out(2)" }, 5.6);
      tl.to(S, { year: 11, duration: 1.75, ease: "power1.in" }, 5.92);
      tl.to(S, { bar: 0.06, duration: 0.12 }, 6.5); tl.to(S, { bar: 0, duration: 0.2, ease: "bounce.out" }, 6.63);
      // slows, ends exhausted: half-lidded, a sigh (push in on the face)
      tl.to(S, { run: 0, duration: 1.0, ease: "power2.inOut" }, 6.2);
      tl.to(S, { slump: 1, sweat: 0.5, duration: 0.7, ease: "power2.inOut" }, 6.6);
      tl.to(S, { ex: 1, gx: 0, duration: 0.45, ease: "power2.out" }, 6.55);
      tl.to(S, { dist: 4.5, ty: 1.84, duration: 0.8, ease: "power2.inOut" }, 6.75);
      tl.to(S, { sigh: 1, duration: 0.5, ease: "sine.inOut" }, 7.0); tl.to(S, { sigh: 0, duration: 0.45, ease: "sine.inOut" }, 7.5);
      tl.to(S, { zero: 1, duration: 0.15 }, 7.45);
