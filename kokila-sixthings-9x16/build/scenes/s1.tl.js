      /* Scene 1 NIDRA. Shots: wide (slow settle) | cut close on the face + clock (alarm, slam) | cut wide (the night passes) | slow move to the orbs.
         Face blends (assets/js/face2d.js FACE): g1 sleep->grimace, pk one eye peeks, g2 ->smirk, g3 ->sleep, g4 ->content.
         Every move is one smooth tween; the clock wobble is 3.2 Hz; nothing is a one- or two-frame state. */
      const S = { az: 30 * D, el: 24 * D, dist: 8.2, tx: 0.2, ty: 1.5, tz: -0.7, ring: 0, arm: 0, slam: 0, squash: 1, tilt: 0, hand: 0, day: 0, zz: 0, impact: 0, inv: 0,
                  g1: 0, pk: 0, g2: 0, g3: 0, g4: 0, snore: 1, sink: 0, pop: 0 };
      tl.to(S, { dist: 7.2, az: 27 * D, duration: 1.15, ease: "sine.out" }, 0);
      tl.to(S, { zz: 1, duration: 0.2 }, 0.5);
      // (cut) alarm rings ("excessive sleep"): close on the face + clock; grimace, then one eye peeks
      tl.set(S, { dist: 3.9, az: 21 * D, el: 16 * D, tx: 0.58, ty: 1.34, tz: -1.15 }, 1.18);
      tl.to(S, { dist: 3.6, duration: 1.24, ease: "none" }, 1.19);
      tl.to(S, { ring: 1, duration: 0.12, ease: "sine.out" }, 1.31);
      tl.to(S, { g1: 1, snore: 0, duration: 0.2, ease: "power2.out" }, 1.31);
      pop(1.31, 1);
      tl.to(S, { pk: 1, duration: 0.2, ease: "power2.out" }, 1.52);
      tl.to(S, { arm: 1, duration: 0.3, ease: "sine.inOut" }, 1.42);
      tl.to(S, { slam: 1, duration: 0.27, ease: "sine.in" }, 1.72);
      // slam at 1.99: clock squashes, ringing stops, smug smirk, head sinks into the pillow
      tl.to(S, { ring: 0, duration: 0.12, ease: "sine.out" }, 1.99);
      bump(1.99, 1, "impact");
      tl.to(S, { squash: 0.74, tilt: 0.1, duration: 0.1, ease: "sine.out" }, 1.99);
      tl.to(S, { squash: 1, tilt: 0, duration: 0.5, ease: "sine.inOut" }, 2.09);
      tl.to(S, { g2: 1, duration: 0.22, ease: "power2.out" }, 2.01);
      pop(2.02, -0.5);
      tl.to(S, { sink: 1, duration: 0.4, ease: "power2.out" }, 2.07);
      tl.to(S, { arm: 0, duration: 0.45, ease: "sine.inOut" }, 2.3);
      // (cut) "It destroys your life": wide, slow arc; clock hands race, night -> day -> night; back to soft snoring
      tl.set(S, { dist: 7.2, el: 24 * D, tx: 0.2, ty: 1.0, tz: -0.65, az: 12 * D }, 2.45);
      tl.to(S, { az: -4 * D, duration: 1.3, ease: "sine.inOut" }, 2.46);
      tl.to(S, { hand: 2, duration: 1.3, ease: "sine.inOut" }, 2.51);
      tl.to(S, { day: 1, duration: 0.5, ease: "sine.inOut" }, 2.59);
      tl.to(S, { day: 0, duration: 0.55, ease: "sine.inOut" }, 3.13);
      tl.to(S, { g3: 1, snore: 1, duration: 0.4, ease: "sine.inOut" }, 2.77);
      // "stealing your time, discipline and opportunities": orbs leave, content smile
      tl.to(S, { dist: 5.2, el: 18 * D, tx: 0.42, ty: 1.78, tz: -0.6, duration: 1.0, ease: "sine.inOut" }, 3.77);
      tl.to(S, { az: 9 * D, duration: 2.75, ease: "sine.inOut" }, 3.78);
      tl.to(S, { g4: 1, snore: 0, duration: 0.4, ease: "sine.inOut" }, 4.12);
      tl.to(S, { zz: 0, duration: 0.3 }, 4.32);
