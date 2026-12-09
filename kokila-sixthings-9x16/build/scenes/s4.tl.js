      /* Scene 4 KRODH (anger): red face + steam + gauge in the red; the bridge to the other person snaps; five stars fall. */
      const S = { az: 8 * D, el: 5 * D, dist: 5.3, tx: -1.95, ty: 2.2, tz: 0, shake: 0, flush: 0, steam: 0, needle: 0, rage: 0, crack: 0, brk: 0, turn: 0, stars: 0, shock: 0,
                  eye: 0, wide: 0, pupil: 1, brow: 0, mOpen: 0, mW: 0.6, smile: -0.3, teeth: 0, oSmile: 0.3, oEye: 0 };
      tl.to(S, { flush: 1, brow: -1, rage: 1, duration: 0.9, ease: "power2.in" }, 0.25);
      tl.to(S, { mOpen: 0.42, mW: 1.6, duration: 0.2 }, 0.6); tl.set(S, { teeth: 1 }, 0.62);
      tl.to(S, { needle: 0.55, duration: 0.8, ease: "power1.in" }, 0.3);
      tl.to(S, { needle: 1, duration: 0.14, ease: "power3.in" }, 1.17);
      tl.set(S, { shake: 1 }, 1.31); tl.to(S, { shake: 0.25, duration: 0.4 }, 1.32);
      tl.to(S, { steam: 1, duration: 0.3 }, 0.9);
      // pull wide: two islands joined by a glowing bridge
      tl.to(S, { dist: 7.8, az: 0, el: 9 * D, tx: 0.0, ty: 1.45, tz: 0, shake: 0, duration: 0.75, ease: "power3.inOut" }, 2.6);
      tl.to(S, { crack: 1, duration: 0.3, ease: "power2.in" }, 3.62);
      tl.set(S, { shake: 1 }, 3.99); tl.to(S, { shake: 0, duration: 0.35, ease: "power2.out" }, 4.0);
      tl.to(S, { brk: 1, duration: 0.5, ease: "power1.in" }, 3.99);
      tl.to(S, { turn: 1, oSmile: -1, oEye: 0.45, duration: 0.45, ease: "power2.inOut" }, 4.12);
      // "reputation": five stars above the hero fall and shatter
      tl.to(S, { dist: 6.6, tx: -1.2, ty: 1.85, az: 4 * D, duration: 0.5, ease: "power2.inOut" }, 4.6);
      tl.to(S, { stars: 1, duration: 0.4, ease: "none" }, 4.45);
      tl.to(S, { steam: 0, flush: 0.35, rage: 0, shock: 1, wide: 1, pupil: 0.6, brow: 1, mOpen: 0.9, mW: 0.8, duration: 0.2, ease: "power2.out" }, 5.1);
      tl.set(S, { teeth: 0 }, 5.12);
