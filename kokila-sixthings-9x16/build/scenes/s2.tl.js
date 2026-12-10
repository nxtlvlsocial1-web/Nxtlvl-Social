      /* Scene 2 TANDRA (fake busyness). Face blends: frantic (sweat, eyes dart up to the sign) -> exhausted (sigh).
         The run is 1.7 strides a second with sine limbs; the belt marks and the year counter move in steps the eye can follow. */
      const S = { az: 22 * D, el: 10 * D, dist: 7.6, tx: 0, ty: 1.9, tz: -0.2, shake: 0, phase: 0, belt: 0, run: 1, slump: 0, items: 0, sweat: 1, bar: 0, zero: 0, year: 0, yearIn: 0,
                  ex: 0, gy: 0, gx: 0, pop: 0, sigh: 0 };
      tl.to(S, { phase: 10.5 * 6.2, belt: 1.5 * 6.2, duration: 6.2, ease: "none" }, 0);
      tl.to(S, { phase: 10.5 * 6.2 + 7.35, belt: 1.5 * 6.2 + 1.05, duration: 1.4, ease: "power2.out" }, 6.2);
      tl.to(S, { items: 1, duration: 0.6, ease: "power2.out" }, 0.1);
      // short wide, then one smooth move to a medium close-up on the frantic face (under the card)
      tl.to(S, { dist: 4.2, az: 14 * D, el: 4 * D, ty: 1.98, tz: 0.1, duration: 0.95, ease: "sine.inOut" }, 0.65);
      tl.to(S, { dist: 3.8, duration: 2.15, ease: "none" }, 1.62);
      // "but productivity is zero" (cut): the PROGRESS sign over his head; he glances up; the bar tries and drops; 0% turns red
      tl.set(S, { dist: 5.8, az: 6 * D, el: 6 * D, tx: 0, ty: 2.5, tz: -0.5 }, 3.8);
      tl.to(S, { gy: 1, duration: 0.25, ease: "power2.out" }, 4.0);
      tl.to(S, { bar: 0.16, duration: 0.3, ease: "power2.out" }, 4.2); tl.to(S, { bar: 0, duration: 0.35, ease: "power2.in" }, 4.55);
      tl.to(S, { zero: 1, duration: 0.12, ease: "sine.out" }, 5.04); tl.to(S, { zero: 0.45, duration: 0.5, ease: "sine.inOut" }, 5.16);
      bump(5.04, 0.7); pop(5.04, 1);
      tl.to(S, { items: 0, duration: 0.33, ease: "power2.in" }, 5.2);
      // "You just waste years" (cut): the year counter ticks beside him, a year every 5 frames
      tl.set(S, { dist: 4.9, az: 4 * D, el: 4 * D, tx: -0.62, ty: 1.98, tz: 0 }, 5.56);
      tl.to(S, { gy: 0, gx: -0.9, duration: 0.25 }, 5.6);
      tl.to(S, { yearIn: 1, duration: 0.3, ease: "power2.out" }, 5.6);
      tl.to(S, { year: 10, duration: 1.67, ease: "none" }, 5.9);
      // slows, ends exhausted: half-lidded, a sigh (push in on the face)
      tl.to(S, { run: 0, duration: 1.0, ease: "power2.inOut" }, 6.2);
      tl.to(S, { slump: 1, sweat: 0.5, duration: 0.7, ease: "power2.inOut" }, 6.6);
      tl.to(S, { ex: 1, gx: 0, duration: 0.45, ease: "power2.out" }, 6.55);
      tl.to(S, { dist: 4.5, ty: 1.84, duration: 0.8, ease: "sine.inOut" }, 6.75);
      tl.to(S, { sigh: 1, duration: 0.5, ease: "sine.inOut" }, 7.0); tl.to(S, { sigh: 0, duration: 0.45, ease: "sine.inOut" }, 7.5);
