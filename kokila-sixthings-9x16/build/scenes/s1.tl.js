      /* Scene 1 NIDRA. Times are the 8 s test's times minus 0.43 (this scene starts at tight 11.93, the test at 11.50).
         Face blends (assets/js/face2d.js FACE): g1 sleep->grimace, pk one eye peeks, g2 ->smirk, g3 ->sleep, g4 ->content. */
      const S = { az: 30 * D, el: 24 * D, dist: 8.2, tx: 0.2, ty: 1.5, tz: -0.7, ring: 0, arm: 0, slam: 0, squash: 1, tilt: 0, hand: 0, day: 0, zz: 0, impact: 0, inv: 0,
                  g1: 0, pk: 0, g2: 0, g3: 0, g4: 0, snore: 1, sink: 0, pop: 0 };
      tl.to(S, { dist: 6.6, az: 27 * D, duration: 1.05, ease: "power2.out" }, 0);
      tl.to(S, { zz: 1, duration: 0.2 }, 0.5);
      // alarm rings ("excessive sleep"): close on the face + clock; grimace, then one eye peeks
      tl.to(S, { dist: 3.75, az: 21 * D, el: 16 * D, tx: 0.58, ty: 1.34, tz: -1.15, duration: 0.5, ease: "power3.inOut" }, 1.05);
      tl.to(S, { ring: 1, duration: 0.06, ease: "none" }, 1.31);
      tl.to(S, { g1: 1, snore: 0, duration: 0.13, ease: "power2.out" }, 1.31);
      tl.to(S, { pop: 1, duration: 0.06, ease: "power2.out" }, 1.31); tl.to(S, { pop: 0, duration: 0.35, ease: "elastic.out(1.2, 0.4)" }, 1.37);
      tl.to(S, { pk: 1, duration: 0.16, ease: "power2.out" }, 1.53);
      tl.to(S, { arm: 1, duration: 0.26, ease: "back.out(1.6)" }, 1.57);
      tl.to(S, { slam: 1, duration: 0.13, ease: "power3.in" }, 1.86);
      // slam: clock squashes, ringing stops, smug smirk, head sinks into the pillow
      tl.set(S, { ring: 0, impact: 1 }, 1.99);
      tl.to(S, { impact: 0, duration: 0.4, ease: "power2.out" }, 2.0);
      tl.to(S, { squash: 0.68, tilt: 0.12, duration: 0.05, ease: "power1.out" }, 1.99);
      tl.to(S, { squash: 1, tilt: 0, duration: 0.55, ease: "elastic.out(1.1, 0.35)" }, 2.04);
      tl.to(S, { dist: 3.55, duration: 0.42, ease: "power1.out" }, 1.99);
      tl.to(S, { g2: 1, duration: 0.18, ease: "power2.out" }, 2.01);
      tl.to(S, { pop: -0.6, duration: 0.08, ease: "power2.out" }, 2.02); tl.to(S, { pop: 0, duration: 0.4, ease: "elastic.out(1.2, 0.4)" }, 2.1);
      tl.to(S, { sink: 1, duration: 0.4, ease: "power2.out" }, 2.07);
      tl.to(S, { arm: 0, duration: 0.3, ease: "power2.inOut" }, 2.35);
      // "It destroys your life": orbit, clock hands race, night -> day -> night; back to soft snoring
      tl.to(S, { dist: 7.2, el: 24 * D, tx: 0.2, ty: 1.0, tz: -0.65, duration: 0.5, ease: "power2.inOut" }, 2.43);
      tl.to(S, { az: -14 * D, duration: 1.3, ease: "power2.inOut" }, 2.47);
      tl.to(S, { hand: 16, duration: 1.3, ease: "power2.inOut" }, 2.51);
      tl.to(S, { day: 1, duration: 0.5, ease: "sine.inOut" }, 2.59);
      tl.to(S, { day: 0, duration: 0.55, ease: "sine.inOut" }, 3.13);
      tl.to(S, { g3: 1, snore: 1, duration: 0.4, ease: "sine.inOut" }, 2.77);
      // "stealing your time, discipline and opportunities": orbs leave, content smile
      tl.to(S, { dist: 5.2, el: 18 * D, tx: 0.42, ty: 1.78, tz: -0.6, duration: 0.7, ease: "power2.inOut" }, 3.77);
      tl.to(S, { az: 9 * D, duration: 2.75, ease: "sine.inOut" }, 3.77);
      tl.to(S, { g4: 1, snore: 0, duration: 0.4, ease: "sine.inOut" }, 4.12);
      tl.to(S, { zz: 0, duration: 0.3 }, 4.32);
