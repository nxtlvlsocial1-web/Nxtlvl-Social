      /* Scene 1 NIDRA. Times are the 8 s test's times minus 0.43 (this scene starts at tight 11.93, the test at 11.50). */
      const S = { az: 31 * D, el: 26 * D, dist: 10.6, tx: 0, ty: 1.55, tz: -0.5, ring: 0, arm: 0, slam: 0, squash: 1, tilt: 0, hand: 0, day: 0, zz: 0, impact: 0, inv: 0,
                  eyeL: 1, eyeR: 1, squeeze: 0, brow: 0, mOpen: 0.5, mW: 0.6, smile: 0, smirk: 0, teeth: 0, snore: 1, sink: 0 };
      tl.to(S, { dist: 8.6, az: 28 * D, duration: 1.05, ease: "power2.out" }, 0);
      tl.to(S, { zz: 1, duration: 0.2 }, 0.5);
      // alarm rings ("excessive sleep"): squeeze, knit brows, grimace; one eye peeks
      tl.to(S, { dist: 4.7, az: 22 * D, el: 17 * D, tx: 0.6, ty: 1.42, tz: -1.15, duration: 0.55, ease: "power3.inOut" }, 1.07);
      tl.to(S, { ring: 1, duration: 0.06, ease: "none" }, 1.31);
      tl.to(S, { squeeze: 1, brow: -1, mOpen: 0.55, mW: 1.55, snore: 0, duration: 0.12, ease: "power2.out" }, 1.31);
      tl.set(S, { teeth: 1 }, 1.33);
      tl.to(S, { eyeR: 0.42, squeeze: 0.35, duration: 0.14, ease: "power2.out" }, 1.53);
      tl.to(S, { arm: 1, duration: 0.26, ease: "back.out(1.6)" }, 1.57);
      tl.to(S, { slam: 1, duration: 0.13, ease: "power3.in" }, 1.86);
      // slam: clock squashes, ringing stops, smirk, eyes shut, head sinks into the pillow
      tl.set(S, { ring: 0, impact: 1, teeth: 0 }, 1.99);
      tl.to(S, { impact: 0, duration: 0.4, ease: "power2.out" }, 2.0);
      tl.to(S, { squash: 0.68, tilt: 0.12, duration: 0.05, ease: "power1.out" }, 1.99);
      tl.to(S, { squash: 1, tilt: 0, duration: 0.55, ease: "elastic.out(1.1, 0.35)" }, 2.04);
      tl.to(S, { dist: 4.45, duration: 0.42, ease: "power1.out" }, 1.99);
      tl.to(S, { eyeR: 1, squeeze: 0, brow: 0.6, mOpen: 0, mW: 0.6, smile: 1, smirk: 1, duration: 0.16, ease: "power2.out" }, 2.01);
      tl.to(S, { sink: 1, duration: 0.4, ease: "power2.out" }, 2.07);
      tl.to(S, { arm: 0, duration: 0.3, ease: "power2.inOut" }, 2.35);
      // "It destroys your life": orbit, clock hands race, night -> day -> night
      tl.to(S, { dist: 8.0, el: 25 * D, tx: 0.2, ty: 1.0, tz: -0.65, duration: 0.5, ease: "power2.inOut" }, 2.43);
      tl.to(S, { az: -16 * D, duration: 1.3, ease: "power2.inOut" }, 2.47);
      tl.to(S, { hand: 16, duration: 1.3, ease: "power2.inOut" }, 2.51);
      tl.to(S, { day: 1, duration: 0.5, ease: "sine.inOut" }, 2.59);
      tl.to(S, { day: 0, duration: 0.55, ease: "sine.inOut" }, 3.13);
      tl.to(S, { smirk: 0, smile: 0.15, mOpen: 0.5, brow: 0, snore: 1, duration: 0.4, ease: "sine.inOut" }, 2.77);
      // "stealing your time, discipline and opportunities": orbs leave, content smile
      tl.to(S, { dist: 5.9, el: 19 * D, tx: 0.42, ty: 1.76, tz: -0.6, duration: 0.7, ease: "power2.inOut" }, 3.77);
      tl.to(S, { az: 9 * D, duration: 2.75, ease: "sine.inOut" }, 3.77);
      tl.to(S, { mOpen: 0, smile: 0.8, brow: 0.3, snore: 0, duration: 0.4, ease: "sine.inOut" }, 4.12);
      tl.to(S, { zz: 0, duration: 0.3 }, 4.32);
