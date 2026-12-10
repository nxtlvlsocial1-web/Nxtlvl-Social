      /* Scene 1 NIDRA. Four shots joined by cuts, each with only a slow drift: wide | close on the face + clock (alarm, slam) | wide (the night passes) | the orbs.
         Face blends (assets/js/face2d.js FACE): g1 sleep->grimace, pk one eye peeks, g2 ->smirk, g3 ->sleep, g4 ->content.
         The clock wobble is 2.2 Hz and small; nothing is a one- or two-frame state. */
      const S = { az: 28.5 * D, el: 24 * D, dist: 7.6, tx: 0.2, ty: 1.5, tz: -0.7, ring: 0, arm: 0, slam: 0, squash: 1, tilt: 0, hand: 0, day: 0, zz: 0, impact: 0, inv: 0,
                  g1: 0, pk: 0, g2: 0, g3: 0, g4: 0, snore: 1, sink: 0, pop: 0 };
      tl.to(S, { dist: 7.25, az: 27 * D, duration: 1.17, ease: "none" }, 0);
      tl.to(S, { zz: 1, duration: 0.2 }, 0.5);
      // (cut) alarm rings ("excessive sleep"): close on the face + clock; grimace, then one eye peeks
      tl.set(S, { dist: 3.9, az: 21 * D, el: 16 * D, tx: 0.58, ty: 1.34, tz: -1.15 }, 1.18);
      tl.to(S, { dist: 3.65, duration: 1.24, ease: "none" }, 1.19);
      tl.to(S, { ring: 1, duration: 0.15, ease: "sine.out" }, 1.31);
      tl.to(S, { g1: 1, snore: 0, duration: 0.2, ease: "power2.out" }, 1.31);
      pop(1.31, 1);
      tl.to(S, { pk: 1, duration: 0.2, ease: "power2.out" }, 1.52);
      tl.to(S, { arm: 1, duration: 0.55, ease: "none" }, 1.2);
      tl.to(S, { slam: 1, duration: 0.24, ease: "sine.in" }, 1.75);
      // slam at 1.99: clock squashes, ringing stops, smug smirk, head sinks into the pillow
      tl.to(S, { ring: 0, duration: 0.15, ease: "sine.out" }, 1.99);
      bump(1.99, 1, "impact");
      tl.to(S, { squash: 0.82, tilt: 0.07, duration: 0.12, ease: "sine.out" }, 1.99);
      tl.to(S, { squash: 1, tilt: 0, duration: 0.34, ease: "sine.inOut" }, 2.11);
      tl.to(S, { g2: 1, duration: 0.22, ease: "power2.out" }, 2.01);
      pop(2.02, -0.5);
      tl.to(S, { sink: 1, duration: 0.4, ease: "power2.out" }, 2.07);
      tl.to(S, { arm: 0, duration: 0.7, ease: "sine.inOut" }, 2.3);
      // (cut) "It destroys your life": wide, slow arc; clock hands race, night -> day -> night; back to soft snoring
      tl.set(S, { dist: 7.2, el: 24 * D, tx: 0.2, ty: 1.0, tz: -0.65, az: 8 * D }, 2.45);
      tl.to(S, { az: 4 * D, duration: 1.3, ease: "none" }, 2.46);
      tl.to(S, { hand: 2, duration: 1.3, ease: "sine.inOut" }, 2.51);
      tl.to(S, { day: 1, duration: 0.5, ease: "sine.inOut" }, 2.59);
      tl.to(S, { day: 0, duration: 0.55, ease: "sine.inOut" }, 3.13);
      tl.to(S, { g3: 1, snore: 1, duration: 0.4, ease: "sine.inOut" }, 2.77);
      // (cut) "stealing your time, discipline and opportunities": orbs leave, content smile
      tl.set(S, { dist: 5.25, el: 18 * D, tx: 0.42, ty: 1.78, tz: -0.6, az: 5 * D }, 3.77);
      tl.to(S, { az: 9 * D, dist: 5.1, duration: 2.75, ease: "none" }, 3.78);
      tl.to(S, { g4: 1, snore: 0, duration: 0.4, ease: "sine.inOut" }, 4.12);
      tl.to(S, { zz: 0, duration: 0.3 }, 4.32);
