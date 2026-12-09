      /* Scene 6 DIRGHA SUTRATA (procrastination): tasks stamped LATER onto the tomorrow pile; LATER turns to NEVER. */
      const S = { az: -8 * D, el: 11 * D, dist: 7.8, tx: 0, ty: 2.05, tz: 0, shake: 0, shrug: 0, cal: 0, blockIn: 0, rot: 0, fall: 0, shock: 0, look: 1,
                  s0: 0, s1: 0, s2: 0, s3: 0, m0: 0, m1: 0, m2: 0, m3: 0,
                  eye: 0.25, wide: 0, pupil: 1, brow: 0, mOpen: 0, mW: 0.6, smile: 0.15 };
      tl.to(S, { dist: 7.2, duration: 2.6, ease: "power1.out" }, 0);
      // "You often say, I'll do it later": shrug + easy smile (close on the face)
      tl.to(S, { dist: 4.9, az: -4 * D, el: 6 * D, ty: 2.08, tz: -0.2, duration: 0.5, ease: "power3.inOut" }, 3.2);
      tl.to(S, { look: 0, duration: 0.3 }, 3.3);
      tl.to(S, { shrug: 1, eye: 0.5, brow: 0.7, smile: 1, duration: 0.28, ease: "back.out(2)" }, 3.9);
      tl.to(S, { cal: 7, duration: 2.6, ease: "none" }, 3.3);
      // tasks get stamped LATER and slide to the tomorrow pile
      tl.to(S, { dist: 7.3, az: -6 * D, el: 12 * D, ty: 1.75, tz: 0.1, duration: 0.45, ease: "power3.inOut" }, 4.3);
      tl.to(S, { shrug: 0.25, duration: 0.4 }, 4.5);
      [4.4, 4.62, 4.84, 5.06].forEach((t, i) => { tl.to(S, { ["s" + i]: 1, duration: 0.12, ease: "back.out(4)" }, t); tl.to(S, { ["m" + i]: 1, duration: 0.36, ease: "power2.inOut" }, t + 0.16); });
      // "later quietly turns to never": the LATER block rolls over to NEVER; pile collapses; shock
      tl.to(S, { blockIn: 1, duration: 0.4, ease: "back.out(1.6)" }, 5.2);
      tl.to(S, { dist: 8.3, ty: 2.35, az: 0, el: 8 * D, duration: 0.5, ease: "power2.inOut" }, 5.1);
      tl.to(S, { rot: 0.14, duration: 0.9, ease: "sine.inOut" }, 5.7);
      tl.to(S, { rot: 1, duration: 0.36, ease: "back.out(1.6)" }, 6.68);
      tl.set(S, { shake: 1 }, 6.98); tl.to(S, { shake: 0, duration: 0.3, ease: "power2.out" }, 6.99);
      tl.to(S, { fall: 1, duration: 0.4, ease: "none" }, 6.95);
      tl.to(S, { shock: 1, shrug: 0, eye: 0, wide: 1, pupil: 0.55, brow: 1, smile: 0, mOpen: 1.25, mW: 0.85, duration: 0.12, ease: "power2.out" }, 6.96);
      tl.to(S, { dist: 7.0, ty: 2.45, duration: 0.45, ease: "power2.out" }, 6.9);
